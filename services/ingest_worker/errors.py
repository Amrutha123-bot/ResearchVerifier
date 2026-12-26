"""Explicit failure types used by the ingestion pipeline."""

import httpx
from qdrant_client.http.exceptions import (
    ResponseHandlingException,
    UnexpectedResponse,
)
from sqlalchemy.exc import DBAPIError


class PermanentIngestionError(Exception):
    """An ingestion failure that should not be retried."""


class RetryableIngestionError(Exception):
    """A temporary ingestion failure that may succeed on retry."""


def is_retryable_error(error: Exception) -> bool:
    """Return whether an ingestion failure is safe to retry."""

    if isinstance(error, RetryableIngestionError):
        return True

    if isinstance(error, PermanentIngestionError):
        return False

    if isinstance(error, DBAPIError):
        return error.connection_invalidated

    if isinstance(
        error,
        (
            httpx.TimeoutException,
            httpx.ConnectError,
            httpx.NetworkError,
            httpx.RemoteProtocolError,
        ),
    ):
        return True

    if isinstance(error, UnexpectedResponse):
        return (
            error.status_code in (408, 429)
            or (
                error.status_code is not None
                and 500 <= error.status_code <= 599
            )
        )

    if isinstance(error, ResponseHandlingException):
        return (
            error.source is not error
            and is_retryable_error(error.source)
        )

    return False

class LeaseLostError(RetryableIngestionError):
    """Raised when a worker loses ownership of a document lease."""


class ActiveLeaseError(Exception):
    """Raised when a document is still owned by an active worker lease."""