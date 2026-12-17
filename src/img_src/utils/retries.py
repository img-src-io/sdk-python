import asyncio
import random
import time
from datetime import datetime
from email.utils import parsedate_to_datetime
from typing import Awaitable, Callable, Optional

import httpx


class BackoffStrategy:
    initial_interval: int
    max_interval: int
    exponent: float
    max_elapsed_time: int

    def __init__(
        self,
        initial_interval: int,
        max_interval: int,
        exponent: float,
        max_elapsed_time: int,
    ):
        self.initial_interval = initial_interval
        self.max_interval = max_interval
        self.exponent = exponent
        self.max_elapsed_time = max_elapsed_time


class RetryConfig:
    strategy: str
    backoff: BackoffStrategy
    retry_connection_errors: bool

    def __init__(
        self, strategy: str, backoff: BackoffStrategy, retry_connection_errors: bool
    ):
        self.strategy = strategy
        self.backoff = backoff
        self.retry_connection_errors = retry_connection_errors


class TemporaryError(Exception):
    response: httpx.Response
    retry_after: Optional[int]

    def __init__(self, response: httpx.Response):
        self.response = response
        self.retry_after = _parse_retry_after_header(response)


def _parse_retry_after_header(response: httpx.Response) -> Optional[int]:
    """Parse Retry-After header from response.

    Returns:
        Retry interval in milliseconds, or None if header is missing or invalid.
    """
    retry_after_header = response.headers.get("retry-after")
    if not retry_after_header:
        return None

    try:
        seconds = float(retry_after_header)
        return round(seconds * 1000)
    except ValueError:
        pass

    try:
        retry_date = parsedate_to_datetime(retry_after_header)
        delta = (retry_date - datetime.now(retry_date.tzinfo)).total_seconds()
        return round(max(0, delta) * 1000)
    except (ValueError, TypeError):
        pass

    return None


def _backoff_interval(backoff: BackoffStrategy, attempt: int) -> float:
    """Exponential backoff for ``attempt`` (0-based) plus up to 1 s of jitter, in seconds."""
    sleep = (backoff.initial_interval / 1000) * backoff.exponent**attempt + random.uniform(0, 1)
    return min(sleep, backoff.max_interval / 1000)


RETRY_STATUS_CODES = frozenset({429, 500, 502, 503, 504})
"""Responses retried when a RetryConfig is set, subject to :func:`_retryable_response`."""

CONNECTION_ERRORS = (httpx.ConnectError, httpx.TimeoutException)
"""Errors retried with ``retry_connection_errors`` for GET, PUT, PATCH and DELETE."""

PRE_SEND_ERRORS = (httpx.ConnectError, httpx.ConnectTimeout, httpx.PoolTimeout)
"""Errors retried for POST: they happen before any byte of the request is sent."""


def _retryable_response(res: httpx.Response, idempotent: bool) -> bool:
    """Whether ``res`` is worth sending the request again for.

    A 429 without ``Retry-After`` is not retried: the API sends it for quotas such
    as the monthly upload limit, where a retry gets the same answer, and gives no
    wait to honour otherwise. A non-idempotent request is retried
    only on a 429 with ``Retry-After``: the API's rate limiter sets it and rejects the
    request before it runs, while a 5xx can follow a request that was already stored.
    """
    if res.status_code not in RETRY_STATUS_CODES:
        return False
    if res.status_code == 429:
        return "retry-after" in res.headers
    return idempotent


def _classify(res: httpx.Response, idempotent: bool) -> httpx.Response:
    if _retryable_response(res, idempotent):
        raise TemporaryError(res)
    return res


def _permanent(config: RetryConfig, exception: Exception, idempotent: bool) -> bool:
    retryable = CONNECTION_ERRORS if idempotent else PRE_SEND_ERRORS
    return not (isinstance(exception, retryable) and config.retry_connection_errors)


def _sleep_within_budget(
    exception: Exception, backoff: BackoffStrategy, start: float, attempt: int
) -> Optional[float]:
    """Seconds to wait before the next attempt, or None once ``max_elapsed_time`` is spent.

    A backoff wait is shortened to the time left. A ``Retry-After`` longer than the
    time left ends the retries at once: retrying sooner would only get another 429.
    """
    remaining = backoff.max_elapsed_time / 1000 - (time.monotonic() - start)
    if remaining <= 0:
        return None
    retry_after = exception.retry_after if isinstance(exception, TemporaryError) else None
    if retry_after is not None and retry_after > 0:
        return retry_after / 1000 if retry_after / 1000 <= remaining else None
    return min(_backoff_interval(backoff, attempt), remaining)


def retry(
    func: Callable[[], httpx.Response], config: RetryConfig, idempotent: bool = True
) -> httpx.Response:
    """Call ``func`` until it returns a non-retryable response or the time budget runs out.

    With ``idempotent=False`` (POST) only failures that prove the request did not
    reach the API are retried: a connection that could not be opened, or a 429
    with ``Retry-After``.
    """
    if config.strategy != "backoff":
        return func()
    backoff = config.backoff
    start = time.monotonic()
    attempt = 0
    while True:
        try:
            return _classify(func(), idempotent)
        except Exception as exception:  # pylint: disable=broad-exception-caught
            if not isinstance(exception, TemporaryError) and _permanent(
                config, exception, idempotent
            ):
                raise
            sleep = _sleep_within_budget(exception, backoff, start, attempt)
            if sleep is None:
                if isinstance(exception, TemporaryError):
                    return exception.response
                raise
            time.sleep(sleep)
            attempt += 1


async def retry_async(
    func: Callable[[], Awaitable[httpx.Response]],
    config: RetryConfig,
    idempotent: bool = True,
) -> httpx.Response:
    """Async version of :func:`retry`."""
    if config.strategy != "backoff":
        return await func()
    backoff = config.backoff
    start = time.monotonic()
    attempt = 0
    while True:
        try:
            return _classify(await func(), idempotent)
        except Exception as exception:  # pylint: disable=broad-exception-caught
            if not isinstance(exception, TemporaryError) and _permanent(
                config, exception, idempotent
            ):
                raise
            sleep = _sleep_within_budget(exception, backoff, start, attempt)
            if sleep is None:
                if isinstance(exception, TemporaryError):
                    return exception.response
                raise
            await asyncio.sleep(sleep)
            attempt += 1
