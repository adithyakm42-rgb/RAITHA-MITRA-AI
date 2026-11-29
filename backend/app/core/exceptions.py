"""
Custom exceptions for Government Data Ingestion Pipeline.
"""

class DataPipelineError(Exception):
    """Base exception for all data pipeline operations."""
    pass


class DataGovAPIError(DataPipelineError):
    """Base exception for data.gov.in API errors."""
    def __init__(self, message: str, status_code: int | None = None, response_body: str | None = None):
        super().__init__(message)
        self.status_code = status_code
        self.response_body = response_body


class DataGovAuthenticationError(DataGovAPIError):
    """Raised when data.gov.in authentication fails (HTTP 401 or 403)."""
    pass


class DataGovNotFoundError(DataGovAPIError):
    """Raised when the requested government resource is not found (HTTP 404)."""
    pass


class DataGovRateLimitError(DataGovAPIError):
    """Raised when government API rate limit is exceeded (HTTP 429)."""
    def __init__(self, message: str, retry_after: int | None = None, **kwargs):
        super().__init__(message, **kwargs)
        self.retry_after = retry_after


class DataGovServerError(DataGovAPIError):
    """Raised when government API returns 5xx internal server errors."""
    pass


class DataGovTimeoutError(DataGovAPIError):
    """Raised when the connection to the government API times out."""
    pass


class DataGovValidationError(DataPipelineError):
    """Raised when API response payload does not conform to the expected schema."""
    pass
