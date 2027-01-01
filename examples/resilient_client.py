"""Domain-agnostic HTTP retry & response-contract helper example.

Demonstrates clean engineering style (typing, bounded exponential backoff,
strict required-field validation) with zero proprietary heuristics.
"""

from __future__ import annotations

import time
from functools import wraps
from typing import Any, Callable, Iterable, TypeVar

T = TypeVar("T")


class ContractValidationError(ValueError):
    """Raised when a payload fails the published API response schema."""


def retry_with_backoff(
    *,
    max_attempts: int = 3,
    base_delay_seconds: float = 0.05,
    retryable_exceptions: tuple[type[BaseException], ...] = (TimeoutError, ConnectionError),
    sleep_fn: Callable[[float], None] = time.sleep,
) -> Callable[[Callable[..., T]], Callable[..., T]]:
    """Retry transient failures with bounded exponential backoff."""
    if max_attempts < 1:
        raise ValueError("max_attempts must be >= 1")

    def decorator(fn: Callable[..., T]) -> Callable[..., T]:
        @wraps(fn)
        def wrapper(*args: Any, **kwargs: Any) -> T:
            attempt = 0
            while True:
                attempt += 1
                try:
                    return fn(*args, **kwargs)
                except retryable_exceptions:
                    if attempt >= max_attempts:
                        raise
                    sleep_fn(base_delay_seconds * (2 ** (attempt - 1)))

        return wrapper

    return decorator


def validate_required_fields(payload: dict[str, Any], required: Iterable[str]) -> dict[str, Any]:
    """Assert that a response dictionary includes every required top-level key."""
    if not isinstance(payload, dict):
        raise ContractValidationError("Response payload must be a JSON object")
    missing = [key for key in required if key not in payload]
    if missing:
        raise ContractValidationError(f"Missing required field(s): {', '.join(missing)}")
    return payload
