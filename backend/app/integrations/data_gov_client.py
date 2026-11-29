
import logging
import time
from typing import Any, Dict, List, Optional

import httpx
from pydantic import BaseModel, Field

from app.core.config import settings
from app.core.exceptions import (
    DataGovAPIError,
    DataGovAuthenticationError,
    DataGovNotFoundError,
    DataGovRateLimitError,
    DataGovServerError,
    DataGovTimeoutError,
    DataGovValidationError,
)

logger = logging.getLogger("raitha_mitra.data_gov_client")


class RawGovernmentRecord(BaseModel):
    state: str
    district: str
    market: str
    commodity: str
    variety: Optional[str] = "Normal"
    arrival_date: str
    min_price: Any
    max_price: Any
    modal_price: Any


class DataGovResponse(BaseModel):
    status: Optional[str] = None
    count: int = 0
    limit: Optional[str] = None
    offset: Optional[str] = None
    total: int = 0
    records: List[RawGovernmentRecord] = Field(default_factory=list)
    rate_limit_limit: Optional[str] = None
    rate_limit_remaining: Optional[str] = None
    rate_limit_reset: Optional[str] = None


def mask_secret(secret: str) -> str:
    """Masks sensitive credentials for safe logging."""
    if not secret:
        return "[NOT SET]"
    if len(secret) <= 8:
        return "****"
    return f"{secret[:3]}****{secret[-4:]}"


class DataGovClient:
    """
    HTTP client for the official data.gov.in agricultural market price API.

    Features:
    - Keeps API keys hidden in logs.
    - Uses browser-like HTTP headers.
    - Avoids problematic environment proxy settings.
    - Retries transient network and server errors.
    - Handles authentication and rate-limit errors.
    - Captures rate-limit response headers.
    """

    def __init__(
        self,
        api_key: Optional[str] = None,
        base_url: Optional[str] = None,
        resource_id: Optional[str] = None,
        timeout: Optional[int] = None,
        max_retries: Optional[int] = None,
        backoff_factor: Optional[float] = None,
        transport: Optional[httpx.BaseTransport] = None,
    ):
        self.api_key = (
            api_key if api_key is not None
            else settings.DATA_GOV_IN_API_KEY
        )

        self.base_url = (
            base_url or settings.DATA_API_BASE_URL
        ).rstrip("/")

        self.resource_id = (
            resource_id or settings.DATA_API_RESOURCE_ID
        )

        self.timeout = (
            timeout
            if timeout is not None
            else settings.DATA_FETCH_TIMEOUT_SECONDS
        )

        self.max_retries = (
            max_retries
            if max_retries is not None
            else settings.DATA_FETCH_MAX_RETRIES
        )

        self.backoff_factor = (
            backoff_factor
            if backoff_factor is not None
            else settings.DATA_FETCH_BACKOFF_FACTOR
        )

        self.transport = transport

        # Headers required for reliable API responses.
        self.headers = {
            "User-Agent": "Mozilla/5.0",
            "Accept": "application/json",
        }

    @property
    def endpoint_url(self) -> str:
        return f"{self.base_url}/{self.resource_id}"

    def fetch_records(
        self,
        state: Optional[str] = None,
        district: Optional[str] = None,
        commodity: Optional[str] = None,
        limit: int = 100,
        offset: int = 0,
    ) -> DataGovResponse:
        """
        Fetches agricultural market price records from data.gov.in.
        """

        if not self.api_key:
            raise DataGovAuthenticationError(
                "DATA_GOV_IN_API_KEY is not configured."
            )

        params: Dict[str, Any] = {
            "api-key": self.api_key,
            "format": "json",
            "limit": limit,
            "offset": offset,
        }

        # Official API filters.
        if state:
            params["filters[state]"] = state

        if district:
            params["filters[district]"] = district

        if commodity:
            params["filters[commodity]"] = commodity

        # Never expose the actual API key in logs.
        log_params = {
            key: value
            for key, value in params.items()
            if key != "api-key"
        }

        log_params["api-key"] = mask_secret(self.api_key)

        logger.info(
            "Querying data.gov.in endpoint=%s params=%s",
            self.endpoint_url,
            log_params,
        )

        last_exception: Optional[Exception] = None

        for attempt in range(1, self.max_retries + 1):

            try:
                with httpx.Client(
                    timeout=self.timeout,
                    transport=self.transport,
                    trust_env=False,
                    follow_redirects=True,
                ) as client:

                    response = client.get(
                        self.endpoint_url,
                        params=params,
                        headers=self.headers,
                    )

                    status_code = response.status_code

                    logger.info(
                        "data.gov.in HTTP status=%s attempt=%s",
                        status_code,
                        attempt,
                    )

                    # Read rate-limit headers.
                    rate_limit = response.headers.get(
                        "x-ratelimit-limit"
                    )

                    rate_remaining = response.headers.get(
                        "x-ratelimit-remaining"
                    )

                    rate_reset = response.headers.get(
                        "x-ratelimit-reset"
                    )

                    # Authentication errors.
                    if status_code in (401, 403):
                        logger.error(
                            "data.gov.in authentication failed: HTTP %s",
                            status_code,
                        )

                        raise DataGovAuthenticationError(
                            (
                                f"Authentication failed with status "
                                f"{status_code}. Check your API key."
                            ),
                            status_code=status_code,
                            response_body=response.text[:500],
                        )

                    # Resource not found.
                    if status_code == 404:
                        raise DataGovNotFoundError(
                            (
                                f"Government resource "
                                f"{self.resource_id} not found."
                            ),
                            status_code=status_code,
                            response_body=response.text[:500],
                        )

                    # Rate limiting.
                    if status_code == 429:
                        retry_after_str = response.headers.get(
                            "retry-after"
                        )

                        retry_after = (
                            int(retry_after_str)
                            if retry_after_str
                            and retry_after_str.isdigit()
                            else None
                        )

                        raise DataGovRateLimitError(
                            "data.gov.in rate limit exceeded.",
                            status_code=status_code,
                            retry_after=retry_after,
                            response_body=response.text[:500],
                        )

                    # Government server errors.
                    if status_code >= 500:
                        logger.warning(
                            "Government server error HTTP %s "
                            "on attempt %s/%s",
                            status_code,
                            attempt,
                            self.max_retries,
                        )

                        raise DataGovServerError(
                            f"Government server error {status_code}.",
                            status_code=status_code,
                            response_body=response.text[:500],
                        )

                    # Other unexpected HTTP errors.
                    if status_code != 200:
                        raise DataGovAPIError(
                            (
                                f"Unexpected HTTP status "
                                f"{status_code} from data.gov.in"
                            ),
                            status_code=status_code,
                            response_body=response.text[:500],
                        )

                    # Parse JSON response.
                    try:
                        data = response.json()

                    except Exception as json_err:
                        raise DataGovValidationError(
                            (
                                "Invalid JSON returned by government "
                                f"API: {json_err}"
                            )
                        ) from json_err

                    # Validate response structure.
                    if (
                        not isinstance(data, dict)
                        or "records" not in data
                    ):
                        raise DataGovValidationError(
                            (
                                "Response JSON does not contain "
                                "the expected 'records' field. "
                                f"Received: {type(data)}"
                            )
                        )

                    # Convert JSON into validated Pydantic model.
                    parsed_response = DataGovResponse.model_validate(
                        data
                    )

                    # Attach rate-limit information.
                    parsed_response.rate_limit_limit = rate_limit
                    parsed_response.rate_limit_remaining = (
                        rate_remaining
                    )
                    parsed_response.rate_limit_reset = rate_reset

                    logger.info(
                        "Successfully received %s records. Total=%s",
                        len(parsed_response.records),
                        parsed_response.total,
                    )

                    return parsed_response

            except (
                httpx.TimeoutException,
                httpx.NetworkError,
            ) as net_err:

                last_exception = net_err

                logger.warning(
                    "Network error on attempt %s/%s: %s",
                    attempt,
                    self.max_retries,
                    net_err,
                )

            except DataGovServerError as server_err:

                last_exception = server_err

            except (
                DataGovAuthenticationError,
                DataGovNotFoundError,
                DataGovRateLimitError,
                DataGovValidationError,
            ):
                raise

            # Exponential backoff before retry.
            if attempt < self.max_retries:

                sleep_seconds = (
                    self.backoff_factor * (2 ** (attempt - 1))
                )

                logger.info(
                    "Retrying data.gov.in request in %.2f seconds",
                    sleep_seconds,
                )

                time.sleep(sleep_seconds)

        # All retry attempts exhausted.
        if isinstance(last_exception, httpx.TimeoutException):
            raise DataGovTimeoutError(
                (
                    "Connection to data.gov.in timed out after "
                    f"{self.max_retries} attempts."
                )
            ) from last_exception

        raise DataGovAPIError(
            (
                "Failed to fetch records from data.gov.in after "
                f"{self.max_retries} attempts: {last_exception}"
            )
        )
    
