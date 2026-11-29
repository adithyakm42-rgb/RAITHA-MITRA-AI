import json
from pathlib import Path
import pytest
import httpx

from app.integrations.data_gov_client import DataGovClient, mask_secret
from app.core.exceptions import (
    DataGovAuthenticationError,
    DataGovNotFoundError,
    DataGovRateLimitError,
    DataGovServerError,
    DataGovTimeoutError,
    DataGovValidationError,
)

FIXTURE_PATH = Path(__file__).parent / "fixtures" / "sample_data_gov_response.json"


@pytest.fixture
def sample_payload():
    with open(FIXTURE_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def test_mask_secret():
    assert mask_secret("") == "[NOT SET]"
    assert mask_secret("short") == "****"
    assert mask_secret("abcdef1234567890abcdef1234567890") == "abc****7890"


def test_fetch_records_success(sample_payload):
    def mock_handler(request: httpx.Request):
        assert "api-key=test_key_123" in str(request.url)
        assert "filters%5Bstate%5D=Karnataka" in str(request.url)
        return httpx.Response(
            200,
            json=sample_payload,
            headers={
                "x-ratelimit-limit": "1000",
                "x-ratelimit-remaining": "980",
                "x-ratelimit-reset": "1701168000"
            }
        )

    transport = httpx.MockTransport(mock_handler)
    client = DataGovClient(api_key="test_key_123", transport=transport)

    response = client.fetch_records(state="Karnataka", limit=100)
    assert response.count == 5
    assert len(response.records) == 5
    assert response.records[0].state == "Karnataka"
    assert response.records[0].commodity == "Ragi (Finger Millet)"
    assert response.rate_limit_remaining == "980"


def test_fetch_records_authentication_failure():
    def mock_handler(request: httpx.Request):
        return httpx.Response(403, json={"status": "failure", "message": "Invalid API key"})

    transport = httpx.MockTransport(mock_handler)
    client = DataGovClient(api_key="bad_key", max_retries=1, transport=transport)

    with pytest.raises(DataGovAuthenticationError) as exc_info:
        client.fetch_records(state="Karnataka")
    assert exc_info.value.status_code == 403


def test_fetch_records_not_found():
    def mock_handler(request: httpx.Request):
        return httpx.Response(404, text="Resource not found")

    transport = httpx.MockTransport(mock_handler)
    client = DataGovClient(api_key="test_key", max_retries=1, transport=transport)

    with pytest.raises(DataGovNotFoundError) as exc_info:
        client.fetch_records(state="Karnataka")
    assert exc_info.value.status_code == 404


def test_fetch_records_rate_limited():
    def mock_handler(request: httpx.Request):
        return httpx.Response(
            429,
            text="Too Many Requests",
            headers={"retry-after": "60"}
        )

    transport = httpx.MockTransport(mock_handler)
    client = DataGovClient(api_key="test_key", max_retries=1, transport=transport)

    with pytest.raises(DataGovRateLimitError) as exc_info:
        client.fetch_records(state="Karnataka")
    assert exc_info.value.status_code == 429
    assert exc_info.value.retry_after == 60


def test_fetch_records_server_error_and_retry(sample_payload):
    attempts = 0

    def mock_handler(request: httpx.Request):
        nonlocal attempts
        attempts += 1
        if attempts < 3:
            return httpx.Response(502, text="Bad Gateway")
        return httpx.Response(200, json=sample_payload)

    transport = httpx.MockTransport(mock_handler)
    client = DataGovClient(api_key="test_key", max_retries=3, backoff_factor=0.01, transport=transport)

    response = client.fetch_records(state="Karnataka")
    assert attempts == 3
    assert len(response.records) == 5


def test_fetch_records_timeout_and_retry():
    attempts = 0

    def mock_handler(request: httpx.Request):
        nonlocal attempts
        attempts += 1
        raise httpx.ReadTimeout("Read timed out")

    transport = httpx.MockTransport(mock_handler)
    client = DataGovClient(api_key="test_key", max_retries=2, backoff_factor=0.01, transport=transport)

    with pytest.raises(DataGovTimeoutError):
        client.fetch_records(state="Karnataka")
    assert attempts == 2


def test_fetch_records_malformed_json_response():
    def mock_handler(request: httpx.Request):
        return httpx.Response(200, text="Not a JSON payload")

    transport = httpx.MockTransport(mock_handler)
    client = DataGovClient(api_key="test_key", max_retries=1, transport=transport)

    with pytest.raises(DataGovValidationError) as exc_info:
        client.fetch_records(state="Karnataka")
    assert "Invalid JSON" in str(exc_info.value)
