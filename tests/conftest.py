"""Test fixtures. Only the HTTP transport is fake: the SDK builds and sends real
httpx requests through ``httpx.MockTransport``, so tests see the exact wire request."""

from __future__ import annotations

import asyncio
import json
from types import SimpleNamespace
from typing import Any, Callable, List, Optional, Union

import httpx
import pytest

from img_src import Imgsrc

SERVER = "http://test.local"

Reply = Union[httpx.Response, Callable[[httpx.Request], httpx.Response]]


def json_response(
    status: int, body: Any, headers: Optional[dict] = None
) -> httpx.Response:
    return httpx.Response(status, json=body, headers=headers)


def error_body(code: str, message: str, status: int, **extra: Any) -> dict:
    return {"error": {"code": code, "message": message, "status": status, **extra}}


class Transport:
    """Records every request and answers with queued responses (the last one repeats)."""

    def __init__(self) -> None:
        self.requests: List[httpx.Request] = []
        self.replies: List[Reply] = []

    def reply(self, *replies: Reply) -> None:
        self.replies = list(replies)

    def _next(self, request: httpx.Request) -> httpx.Response:
        self.requests.append(request)
        assert self.replies, "queue a response with transport.reply(...)"
        reply = self.replies.pop(0) if len(self.replies) > 1 else self.replies[0]
        return reply(request) if callable(reply) else reply

    def handle(self, request: httpx.Request) -> httpx.Response:
        request.read()
        return self._next(request)

    async def handle_async(self, request: httpx.Request) -> httpx.Response:
        await request.aread()
        return self._next(request)

    def client(self) -> httpx.Client:
        return httpx.Client(transport=httpx.MockTransport(self.handle))

    def async_client(self) -> httpx.AsyncClient:
        return httpx.AsyncClient(transport=httpx.MockTransport(self.handle_async))

    @property
    def last(self) -> httpx.Request:
        return self.requests[-1]

    def last_json(self) -> Any:
        return json.loads(self.last.content)


@pytest.fixture
def transport() -> Transport:
    return Transport()


@pytest.fixture
def sdk(transport: Transport):
    client = transport.client()
    async_client = transport.async_client()
    with Imgsrc(
        bearer_auth="imgsrc_test",
        server_url=SERVER,
        client=client,
        async_client=async_client,
    ) as s:
        yield s
    client.close()
    asyncio.run(async_client.aclose())


class Call:
    """Runs ``"resource.method"`` through its sync or its async variant."""

    def __init__(self, sdk: Imgsrc, mode: str) -> None:
        self.sdk = sdk
        self.is_async = mode == "async"

    def __call__(self, operation: str, **kwargs: Any) -> Any:
        resource, method = operation.split(".")
        if self.is_async:
            method += "_async"
        return self.run(getattr(getattr(self.sdk, resource), method)(**kwargs))

    def run(self, result: Any) -> Any:
        """Await ``result`` in async mode, e.g. ``call.run(page.next())``."""
        return asyncio.run(result) if self.is_async else result


@pytest.fixture(params=["sync", "async"])
def call(request, sdk) -> Call:
    return Call(sdk, request.param)


class FakeClock:
    """The retry loop's clock: sleeping only moves time forward, it never waits."""

    def __init__(self) -> None:
        self.now = 0.0
        self.sleeps: List[float] = []

    def monotonic(self) -> float:
        return self.now

    def sleep(self, seconds: float) -> None:
        self.sleeps.append(seconds)
        self.now += seconds

    async def async_sleep(self, seconds: float) -> None:
        self.sleep(seconds)


@pytest.fixture
def clock(monkeypatch) -> FakeClock:
    """Replace the clock, sleeps and jitter of ``img_src.utils.retries`` only."""
    from img_src.utils import retries  # pylint: disable=import-outside-toplevel

    fake = FakeClock()
    monkeypatch.setattr(
        retries, "time", SimpleNamespace(monotonic=fake.monotonic, sleep=fake.sleep)
    )
    monkeypatch.setattr(retries, "asyncio", SimpleNamespace(sleep=fake.async_sleep))
    # No jitter, so each backoff interval is exact.
    monkeypatch.setattr(retries, "random", SimpleNamespace(uniform=lambda a, b: a))
    return fake


# Response bodies in the shapes the API returns (see the OpenAPI schemas).

LINKS = {
    "self": "/api/v1/images/a1b2c3d4e5f60718",
    "delete": "/api/v1/images/a1b2c3d4e5f60718",
}
CDN = "https://cdn.img-src.io/john/blog/2024/photo"

UPLOAD_RESPONSE = {
    "id": "a1b2c3d4e5f60718",
    "hash": "a1b2c3d4e5f60718" + "0" * 48,
    "url": "/john/blog/2024/photo.png",
    "paths": ["blog/2024/photo.png"],
    "is_new": True,
    "size": 1024,
    "format": "png",
    "available_formats": {
        "webp": f"{CDN}.webp",
        "avif": f"{CDN}.avif",
        "jpeg": f"{CDN}.jpeg",
        "png": f"{CDN}.png",
        "jxl": f"{CDN}.jxl",
    },
    "uploaded_at": "2026-12-16T10:00:00.000Z",
    "visibility": "public",
    "_links": LINKS,
}

LIST_ITEM = {
    "id": "a1b2c3d4e5f60718",
    "original_filename": "photo.png",
    "size": 1024,
    "uploaded_at": "2026-12-16T10:00:00.000Z",
    "url": "/api/v1/images/a1b2c3d4e5f60718",
    "cdn_url": f"{CDN}.webp",
    "paths": ["blog/2024/photo.png"],
    "visibility": "public",
}


def list_page(offset: int, count: int, has_more: bool, limit: int = 2) -> dict:
    return {
        "images": [{**LIST_ITEM, "id": f"img{offset + i:013d}"} for i in range(count)],
        "folders": [{"name": "2024", "image_count": 3}],
        "total": 3,
        "limit": limit,
        "offset": offset,
        "has_more": has_more,
        "path_filter": "blog",
    }


METADATA_RESPONSE = {
    "id": "a1b2c3d4e5f60718",
    "metadata": {
        "hash": "a1b2c3d4e5f60718" + "0" * 48,
        "original_filename": "photo.png",
        "size": 1024,
        "uploaded_at": "2026-12-16T10:00:00.000Z",
        "mime_type": "image/png",
        "dominant_color": "ff5733",
    },
    "urls": {
        "original": f"{CDN}.png",
        "webp": f"{CDN}.webp",
        "avif": f"{CDN}.avif",
        "jpeg": f"{CDN}.jpg",
        "png": f"{CDN}.png",
        "jxl": f"{CDN}.jxl",
    },
    "visibility": "private",
    "_links": LINKS,
}

PRESET = {
    "id": "preset_abc123",
    "name": "thumbnail",
    "description": None,
    "params": {"w": 200, "h": 200, "fit": "cover"},
    "created_at": 1765879200,
    "updated_at": 1765879200,
    "usage_count": 0,
}

USER_SETTINGS = {
    "id": "user_123",
    "username": "john",
    "email": "john@example.com",
    "plan": "pro",
    "delivery_formats": ["avif", "webp"],
    "default_quality": 80,
    "default_fit_mode": "cover",
    "theme": "dark",
    "language": "en",
    "created_at": 1765879200,
    "updated_at": 1765879200,
    "total_uploads": 3,
    "storage_used_bytes": 3072,
}

USAGE_RESPONSE = {
    "plan": "free",
    "plan_name": "Free Plan",
    "plan_status": "active",
    "subscription_ends_at": None,
    "plan_limits": {
        "max_uploads_per_month": 100,
        "max_storage_bytes": None,
        "max_bandwidth_per_month": None,
        "max_api_requests_per_month": 10000,
        "max_transformations_per_month": 1000,
    },
    "total_images": 3,
    "storage_used_bytes": 3072,
    "storage_used_mb": 0.0029296875,
    "storage_used_gb": 0.00000286102294921875,
    "current_period": {
        "period": "2026-12",
        "period_start": 1764547200,
        "period_end": 1767225600,
        "uploads": 3,
        "bandwidth_bytes": 0,
        "api_requests": 12,
        "transformations": 4,
    },
    "credits": {"storage_bytes": 0, "api_requests": 0, "transformations": 0},
}
