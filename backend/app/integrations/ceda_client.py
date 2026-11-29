import logging
import time
from datetime import date
from typing import Any, Dict, List, Optional

import httpx

from app.core.config import settings


logger = logging.getLogger("raitha_mitra.ceda_client")


class CEDAAPIError(Exception):
    """Raised when the CEDA API request fails."""


class CEDAAuthenticationError(CEDAAPIError):
    """Raised when CEDA authentication fails."""


class CEDAClient:
    """
    Client for CEDA Agmarknet historical agricultural market prices.

    Uses:
        POST /v1/agmarknet/prices

    Authentication:
        Bearer token
    """

    def __init__(
        self,
        api_key: Optional[str] = None,
        base_url: Optional[str] = None,
        timeout: Optional[int] = None,
        max_retries: Optional[int] = None,
        backoff_factor: Optional[float] = None,
        transport: Optional[httpx.BaseTransport] = None,
    ):
        self.api_key = (
            api_key if api_key is not None else settings.CEDA_API_KEY
        )

        self.base_url = (
            base_url or settings.CEDA_BASE_URL
        ).rstrip("/")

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

        self.endpoint_url = (
            f"{self.base_url}/v1/agmarknet/prices"
        )

        self.headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Accept": "application/json",
            "Content-Type": "application/json",
            "User-Agent": "RaithaMitraAI/1.0",
        }

    def fetch_prices(
        self,
        commodity_id: int,
        state_id: int,
        district_ids: List[int],
        from_date: date,
        to_date: date,
        indicator: str = "price",
    ) -> Dict[str, Any]:
        """
        Fetch historical prices for a commodity and geography.
        """

        if not self.api_key:
            raise CEDAAuthenticationError(
                "CEDA_API_KEY is not configured."
            )

        if commodity_id <= 0 or state_id <= 0:
            raise ValueError(
                "commodity_id and state_id must be positive integers."
            )

        if not district_ids or any(
            district_id <= 0 for district_id in district_ids
        ):
            raise ValueError(
                "Provide at least one valid district ID."
            )

        if from_date > to_date:
            raise ValueError(
                "from_date cannot be later than to_date."
            )

        if indicator not in ("price", "quantity"):
            raise ValueError(
                "indicator must be 'price' or 'quantity'."
            )

        payload = {
            "commodity_id": commodity_id,
            "state_id": state_id,
            "district_id": district_ids,
            "indicator": indicator,
            "from_date": from_date.isoformat(),
            "to_date": to_date.isoformat(),
        }

        last_exception: Optional[Exception] = None

        for attempt in range(1, self.max_retries + 1):

            try:
                with httpx.Client(
                    timeout=self.timeout,
                    transport=self.transport,
                    trust_env=False,
                    follow_redirects=True,
                ) as client:

                    response = client.post(
                        self.endpoint_url,
                        json=payload,
                        headers=self.headers,
                    )

                    status_code = response.status_code

                    logger.info(
                        "CEDA request HTTP %s, attempt %s/%s",
                        status_code,
                        attempt,
                        self.max_retries,
                    )

                    if status_code in (401, 403):
                        raise CEDAAuthenticationError(
                            "CEDA authentication failed. "
                            "Check the configured API key."
                        )

                    if status_code == 429:
                        raise CEDAAPIError(
                            "CEDA rate limit exceeded."
                        )

                    if status_code >= 500:
                        raise CEDAAPIError(
                            f"CEDA server error: HTTP {status_code}. "
                            f"Response: {response.text[:1000]}"
                        )

                    if status_code != 200:
                        raise CEDAAPIError(
                            f"CEDA returned HTTP {status_code}: "
                            f"{response.text[:500]}"
                        )

                    try:
                        data = response.json()

                    except ValueError as exc:
                        raise CEDAAPIError(
                            "CEDA returned invalid JSON."
                        ) from exc

                    if not isinstance(data, (dict, list)):
                        raise CEDAAPIError(
                            "Unexpected CEDA response format."
                        )

                    logger.info(
                        "CEDA historical data request succeeded."
                    )

                    return data

            except CEDAAuthenticationError:
                raise

            except (
                httpx.TimeoutException,
                httpx.NetworkError,
                CEDAAPIError,
            ) as exc:

                last_exception = exc

                logger.warning(
                    "CEDA request failed on attempt %s/%s: %s",
                    attempt,
                    self.max_retries,
                    type(exc).__name__,
                )

                if attempt < self.max_retries:

                    delay = (
                        self.backoff_factor
                        * (2 ** (attempt - 1))
                    )

                    time.sleep(delay)

        # Improved error reporting: expose the actual underlying error.
        if last_exception is not None:
            raise CEDAAPIError(
                f"CEDA request failed after {self.max_retries} attempts. "
                f"Original error: {type(last_exception).__name__}: "
                f"{last_exception}"
            ) from last_exception

        raise CEDAAPIError(
            "CEDA request failed without a recorded exception."
        )