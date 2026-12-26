from sqlalchemy.exc import DBAPIError
import httpx
from qdrant_client.http.exceptions import (
    ResponseHandlingException,
    UnexpectedResponse,
)
from services.ingest_worker.errors import (
    PermanentIngestionError,
    RetryableIngestionError,
    is_retryable_error,
)


def test_explicit_retryable_error_returns_true():
    error = RetryableIngestionError("Temporary service failure")
    assert is_retryable_error(error) is True


def test_permanent_error_returns_false():
    error = PermanentIngestionError("Invalid PDF")
    assert is_retryable_error(error) is False


def test_invalidated_database_connection_is_retryable():
    error = DBAPIError(
        "SELECT 1",
        {},
        Exception("Connection lost"),
        connection_invalidated=True,
    )
    assert is_retryable_error(error) is True


def test_non_invalidated_database_error_is_not_retryable():
    error = DBAPIError(
        "SELECT 1",
        {},
        Exception("Database error"),
        connection_invalidated=False,
    )
    assert is_retryable_error(error) is False


def test_unknown_error_is_not_retryable():
    error = RuntimeError("Unexpected programming error")
    assert is_retryable_error(error) is False

def test_http_timeout_is_retryable():
    assert is_retryable_error(httpx.TimeoutException("timeout")) is True


def test_http_connection_error_is_retryable():
    assert is_retryable_error(httpx.ConnectError("connection lost")) is True


def test_qdrant_server_error_is_retryable():
    error = UnexpectedResponse(503, "Service Unavailable", b"", {})
    assert is_retryable_error(error) is True


def test_qdrant_rate_limit_is_retryable():
    error = UnexpectedResponse(429, "Too Many Requests", b"", {})
    assert is_retryable_error(error) is True


def test_qdrant_client_error_is_not_retryable():
    error = UnexpectedResponse(400, "Bad Request", b"", {})
    assert is_retryable_error(error) is False


def test_qdrant_wrapped_timeout_is_retryable():
    error = ResponseHandlingException(
        httpx.TimeoutException("timeout")
    )
    assert is_retryable_error(error) is True


def test_qdrant_wrapped_unknown_error_is_not_retryable():
    error = ResponseHandlingException(
        ValueError("invalid response")
    )
    assert is_retryable_error(error) is False