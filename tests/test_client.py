"""Behaviour shared by every operation: auth, headers, errors, retries and lifecycle."""

import asyncio
import logging
from datetime import datetime, timedelta, timezone
from email.utils import format_datetime
from types import SimpleNamespace

import httpx
import pydantic
import pytest

import img_src
from img_src import Imgsrc, errors
from img_src.utils import BackoffStrategy, RetryConfig
from tests.conftest import (
    METADATA_RESPONSE,
    PRESET,
    SERVER,
    UPLOAD_RESPONSE,
    USAGE_RESPONSE,
    USER_SETTINGS,
    Call,
    error_body,
    json_response,
    list_page,
)

SETTINGS = {"settings": USER_SETTINGS}


class TestHeaders:
    def test_bearer_token_and_user_agent(self, call, transport):
        transport.reply(json_response(200, SETTINGS))

        call("settings.get_settings")

        headers = transport.last.headers
        assert headers["authorization"] == "Bearer imgsrc_test"
        assert headers["user-agent"] == f"img-src-python/{img_src.VERSION}"
        assert headers["accept"] == "application/json"

    def test_callable_token_is_read_per_request(self, transport):
        tokens = iter(["imgsrc_one", "Bearer imgsrc_two"])
        client = transport.client()
        sdk = Imgsrc(bearer_auth=lambda: next(tokens), server_url=SERVER, client=client)
        transport.reply(json_response(200, SETTINGS))

        sdk.settings.get_settings()
        sdk.settings.get_settings()

        assert [r.headers["authorization"] for r in transport.requests] == [
            "Bearer imgsrc_one",
            "Bearer imgsrc_two",
        ]

    def test_per_call_headers_and_server(self, call, transport):
        transport.reply(json_response(200, SETTINGS))

        call(
            "settings.get_settings",
            server_url="http://other.local/",
            http_headers={"X-E2E-Run": "1"},
        )

        assert transport.last.url == "http://other.local/api/v1/settings"
        assert transport.last.headers["x-e2e-run"] == "1"

    def test_default_server(self):
        sdk = Imgsrc(bearer_auth="imgsrc_test")
        assert sdk.sdk_configuration.get_server_url() == "https://api.img-src.io"


DELETED_AT = "2026-12-16T10:00:00.000Z"

# operation, arguments, method, raw path (with query), success status, success body
OPERATIONS = [
    (
        "images.upload_image",
        {"request": {"file": {"file_name": "photo.png", "content": b"x"}}},
        "POST", "/api/v1/images", 201, UPLOAD_RESPONSE,
    ),
    ("images.list_images", {}, "GET", "/api/v1/images", 200, list_page(0, 1, False)),
    (
        "images.search_images", {"q": "photo"}, "GET", "/api/v1/images/search?q=photo", 200,
        {"results": [], "total": 0, "query": "photo"},
    ),
    (
        "images.get_image", {"id": "img1"}, "GET", "/api/v1/images/img1", 200,
        METADATA_RESPONSE,
    ),
    (
        "images.delete_image", {"id": "img1"}, "DELETE", "/api/v1/images/img1", 200,
        {"success": True, "message": "Image deleted", "deleted_paths": [], "deleted_at": DELETED_AT},
    ),
    (
        "images.create_signed_url", {"id": "img1"}, "POST",
        "/api/v1/images/img1/signed-url", 200,
        {"signed_url": "https://cdn.img-src.io/john/a.webp?sig=x", "expires_at": 1, "expires_in_seconds": 3600},
    ),
    (
        "images.update_visibility", {"id": "img1", "visibility": "public"}, "PATCH",
        "/api/v1/images/img1/visibility", 200,
        {"id": "img1", "visibility": "public", "message": "Visibility updated to public"},
    ),
    (
        "images.delete_image_path", {"username": "john", "filepath": "a/b.png"}, "DELETE",
        "/api/v1/images/path/john/a/b.png", 200,
        {"success": True, "message": "Path deleted", "remaining_paths": [], "image_deleted": True, "deleted_at": DELETED_AT},
    ),
    (
        "presets.list_presets", {}, "GET", "/api/v1/settings/presets", 200,
        {"presets": [PRESET], "total": 1},
    ),
    (
        "presets.create_preset", {"request": {"name": "thumb", "params": {"w": 1}}},
        "POST", "/api/v1/settings/presets", 201, PRESET,
    ),
    (
        "presets.get_preset", {"id": "preset_1"}, "GET",
        "/api/v1/settings/presets/preset_1", 200, PRESET,
    ),
    (
        "presets.update_preset", {"id": "preset_1", "params": {"w": 2}}, "PUT",
        "/api/v1/settings/presets/preset_1", 200, PRESET,
    ),
    (
        "presets.delete_preset", {"name": "thumb"}, "DELETE",
        "/api/v1/settings/presets/thumb", 200,
        {"success": True, "message": "Preset has been deleted"},
    ),
    ("settings.get_settings", {}, "GET", "/api/v1/settings", 200, SETTINGS),
    (
        "settings.update_settings", {"request": {"theme": "dark"}}, "PUT",
        "/api/v1/settings", 200, {**SETTINGS, "message": "Settings updated"},
    ),
    ("usage.get_usage", {}, "GET", "/api/v1/usage", 200, USAGE_RESPONSE),
]

every_operation = pytest.mark.parametrize(
    "operation,kwargs,method,path,status,body",
    OPERATIONS,
    ids=[op[0] for op in OPERATIONS],
)


class TestEveryOperation:
    """Each public operation, sync and async, with the options every method takes."""

    @every_operation
    def test_sends_its_route_with_per_call_options(
        self, call, transport, operation, kwargs, method, path, status, body
    ):
        transport.reply(json_response(status, body))

        res = call(
            operation,
            **kwargs,
            server_url="http://other.local",
            timeout_ms=2000,
            http_headers={"X-E2E-Run": "1"},
        )

        req = transport.last
        assert (req.method, req.url.host, req.url.raw_path.decode()) == (
            method,
            "other.local",
            path,
        )
        assert req.headers["authorization"] == "Bearer imgsrc_test"
        assert req.headers["x-e2e-run"] == "1"
        assert req.extensions["timeout"]["read"] == 2
        assert res.http_meta.request is req
        assert res.http_meta.response.status_code == status

    @every_operation
    def test_raises_the_api_error(
        self, call, transport, operation, kwargs, method, path, status, body
    ):
        transport.reply(json_response(401, error_body("UNAUTHORIZED", "Invalid API key", 401)))

        with pytest.raises(errors.ErrorResponse) as exc:
            call(operation, **kwargs)

        assert exc.value.status_code == 401
        assert exc.value.data.error.code == "UNAUTHORIZED"
        assert str(exc.value) == "Invalid API key"

    @every_operation
    def test_honours_per_call_retries(
        self, call, transport, clock, operation, kwargs, method, path, status, body
    ):
        # A 429 with Retry-After is the one status every method retries, POST included.
        transport.reply(rate_limited("1"), json_response(status, body))

        call(operation, **kwargs, retries=retry_config())

        assert len(transport.requests) == 2
        assert clock.sleeps == [1.0]


# operation, arguments without the path parameter, its name, raw path with {} for it
PATH_PARAMETERS = [
    ("images.get_image", {}, "id", "/api/v1/images/{}"),
    ("images.delete_image", {}, "id", "/api/v1/images/{}"),
    ("images.create_signed_url", {}, "id", "/api/v1/images/{}/signed-url"),
    (
        "images.update_visibility", {"visibility": "public"}, "id",
        "/api/v1/images/{}/visibility",
    ),
    ("images.delete_image_path", {"filepath": "a.png"}, "username", "/api/v1/images/path/{}/a.png"),
    ("presets.get_preset", {}, "id", "/api/v1/settings/presets/{}"),
    ("presets.update_preset", {"params": {"w": 1}}, "id", "/api/v1/settings/presets/{}"),
    ("presets.delete_preset", {}, "name", "/api/v1/settings/presets/{}"),
]

every_path_parameter = pytest.mark.parametrize(
    "operation,kwargs,param,path",
    PATH_PARAMETERS,
    ids=[f"{op}.{param}" for op, _, param, _ in PATH_PARAMETERS],
)


class TestPathParameters:
    @every_path_parameter
    @pytest.mark.parametrize(
        "value,encoded",
        [
            ("../settings", "..%2Fsettings"),
            ("my preset/v2?x=1#top%", "my%20preset%2Fv2%3Fx%3D1%23top%25"),
            ("사진", "%EC%82%AC%EC%A7%84"),
        ],
    )
    def test_is_percent_encoded(
        self, call, transport, operation, kwargs, param, path, value, encoded
    ):
        transport.reply(json_response(404, error_body("NOT_FOUND", "Not found", 404)))

        with pytest.raises(errors.ErrorResponse):
            call(operation, **kwargs, **{param: value})

        assert transport.last.url.raw_path.decode() == path.format(encoded)

    @every_path_parameter
    @pytest.mark.parametrize("value", ["", ".", ".."])
    def test_rejects_values_that_change_the_route(
        self, call, transport, operation, kwargs, param, path, value
    ):
        with pytest.raises(ValueError, match="Invalid path parameter"):
            call(operation, **kwargs, **{param: value})

        assert not transport.requests


class TestErrors:
    def test_rate_limit_exposes_retry_after_and_headers(self, call, transport):
        transport.reply(
            json_response(
                429,
                error_body(
                    "RATE_LIMIT_EXCEEDED",
                    "Too many requests. Please try again later.",
                    429,
                    retry_after=1765882860,
                ),
                headers={
                    "X-RateLimit-Limit": "100",
                    "X-RateLimit-Remaining": "0",
                    "X-RateLimit-Reset": "1765882860",
                    "Retry-After": "30",
                },
            )
        )

        with pytest.raises(errors.ErrorResponse) as exc:
            call("settings.get_settings")

        assert exc.value.data.error.retry_after == 1765882860
        assert exc.value.headers["x-ratelimit-remaining"] == "0"

    def test_validation_error_details(self, call, transport):
        transport.reply(
            json_response(
                400,
                error_body(
                    "VALIDATION_ERROR",
                    "Request validation failed",
                    400,
                    details=[
                        {
                            "path": "default_quality",
                            "message": "Too big",
                            "code": "too_big",
                        }
                    ],
                ),
            )
        )

        with pytest.raises(errors.ErrorResponse) as exc:
            call("settings.update_settings", request={"default_quality": 101})

        assert exc.value.data.error.details[0]["path"] == "default_quality"

    def test_non_json_error_is_default_error(self, call, transport):
        transport.reply(httpx.Response(502, text="Bad gateway"))

        with pytest.raises(errors.ImgsrcDefaultError) as exc:
            call("settings.get_settings")

        assert exc.value.status_code == 502
        assert "Bad gateway" in str(exc.value)

    def test_unexpected_success_status(self, call, transport):
        transport.reply(httpx.Response(204))

        with pytest.raises(errors.ImgsrcDefaultError, match="Unexpected response"):
            call("settings.get_settings")

    def test_malformed_body_is_validation_error(self, call, transport):
        transport.reply(json_response(200, {"settings": {"id": "user_123"}}))

        with pytest.raises(errors.ResponseValidationError) as exc:
            call("settings.get_settings")

        assert exc.value.status_code == 200
        assert isinstance(exc.value.cause, pydantic.ValidationError)

    def test_json_error_outside_the_envelope_is_default_error(self, call, transport):
        # e.g. a JSON error from a proxy in front of the API
        transport.reply(json_response(403, {"message": "Forbidden"}))

        with pytest.raises(errors.ImgsrcDefaultError) as exc:
            call("settings.get_settings")

        assert exc.value.status_code == 403
        assert str(exc.value) == 'API error occurred: Status 403. Body: {"message":"Forbidden"}'

    def test_default_error_message_is_truncated(self, call, transport):
        transport.reply(httpx.Response(500, text="x" * 10_050, headers={"Content-Type": "text/html; charset=utf-8"}))

        with pytest.raises(errors.ImgsrcDefaultError) as exc:
            call("settings.get_settings")

        message = str(exc.value)
        assert message.startswith('API error occurred: Status 500 Content-Type "text/html; charset=utf-8". Body: xxx')
        assert message.endswith("...and 50 more chars")
        assert len(exc.value.body) == 10_050

    def test_error_without_message_falls_back_to_the_body(self, call, transport):
        transport.reply(json_response(401, error_body("UNAUTHORIZED", "", 401)))

        with pytest.raises(errors.ErrorResponse) as exc:
            call("settings.get_settings")

        assert exc.value.data.error.code == "UNAUTHORIZED"
        assert '"UNAUTHORIZED"' in str(exc.value)


def backoff(
    initial: int = 100, maximum: int = 1000, exponent: float = 2, budget: int = 10_000
) -> BackoffStrategy:
    return BackoffStrategy(initial, maximum, exponent, budget)


def retry_config(strategy=None, connection_errors: bool = False) -> RetryConfig:
    return RetryConfig("backoff", strategy or backoff(), connection_errors)


def rate_limited(retry_after=None) -> httpx.Response:
    headers = {"Retry-After": retry_after} if retry_after is not None else None
    return json_response(
        429, error_body("RATE_LIMIT_EXCEEDED", "slow down", 429), headers
    )


def unavailable() -> httpx.Response:
    return json_response(503, error_body("SERVICE_UNAVAILABLE", "busy", 503))


def raise_(error: Exception):
    def reply(request: httpx.Request) -> httpx.Response:
        raise error

    return reply


class TestRetries:
    def test_retries_429_after_retry_after(self, call, transport, clock):
        transport.reply(rate_limited("1"), json_response(200, SETTINGS))

        res = call("settings.get_settings", retries=retry_config())

        assert res.settings_response is not None
        assert len(transport.requests) == 2
        assert clock.sleeps == [1.0]

    def test_retry_after_http_date(self, call, transport, clock):
        when = datetime.now(timezone.utc) + timedelta(seconds=5)
        transport.reply(rate_limited(format_datetime(when, usegmt=True)), json_response(200, SETTINGS))

        call("settings.get_settings", retries=retry_config())

        # The header has whole seconds, so up to one second is lost to truncation.
        assert len(clock.sleeps) == 1
        assert 3.5 < clock.sleeps[0] <= 5

    @pytest.mark.parametrize("header", ["soon", "0", "-5"])
    def test_unusable_retry_after_falls_back_to_backoff(self, call, transport, clock, header):
        transport.reply(rate_limited(header), json_response(200, SETTINGS))

        call("settings.get_settings", retries=retry_config(backoff(initial=250)))

        assert clock.sleeps == [0.25]

    @pytest.mark.parametrize("status", [500, 502, 503, 504])
    def test_retries_temporary_statuses(self, call, transport, clock, status):
        transport.reply(
            json_response(status, error_body("X", "temporary", status)),
            json_response(200, SETTINGS),
        )

        call("settings.get_settings", retries=retry_config())

        assert len(transport.requests) == 2

    @pytest.mark.parametrize("status", [400, 401, 403, 404, 409, 413])
    def test_does_not_retry_client_errors(self, call, transport, clock, status):
        transport.reply(json_response(status, error_body("X", "final", status)))

        with pytest.raises(errors.ErrorResponse) as exc:
            call("settings.get_settings", retries=retry_config())

        assert exc.value.status_code == status
        assert len(transport.requests) == 1
        assert clock.sleeps == []

    def test_backoff_grows_and_is_capped(self, call, transport, clock):
        transport.reply(*[unavailable()] * 5, json_response(200, SETTINGS))

        call(
            "settings.get_settings",
            retries=retry_config(backoff(initial=100, maximum=500, exponent=2)),
        )

        assert clock.sleeps == [0.1, 0.2, 0.4, 0.5, 0.5]

    def test_gives_up_with_the_last_response_within_the_budget(self, call, transport, clock):
        transport.reply(unavailable())

        with pytest.raises(errors.ErrorResponse) as exc:
            call(
                "settings.get_settings",
                retries=retry_config(backoff(initial=250, maximum=250, budget=1000)),
            )

        assert exc.value.status_code == 503
        assert exc.value.data.error.code == "SERVICE_UNAVAILABLE"
        assert clock.sleeps == [0.25, 0.25, 0.25, 0.25]
        assert len(transport.requests) == 5

    def test_last_wait_is_cut_to_the_time_left(self, call, transport, clock):
        transport.reply(unavailable())

        with pytest.raises(errors.ErrorResponse):
            call(
                "settings.get_settings",
                retries=retry_config(backoff(initial=400, maximum=400, budget=1000)),
            )

        assert clock.sleeps == pytest.approx([0.4, 0.4, 0.2])
        assert len(transport.requests) == 4

    def test_jitter_never_drops_the_first_retry(self, call, transport, clock, monkeypatch):
        from img_src.utils import retries  # pylint: disable=import-outside-toplevel

        # The most jitter there can be: a full second on a 100 ms interval.
        monkeypatch.setattr(retries, "random", SimpleNamespace(uniform=lambda a, b: b))
        transport.reply(unavailable(), json_response(200, SETTINGS))

        call(
            "settings.get_settings",
            retries=retry_config(backoff(initial=100, maximum=5000, budget=1000)),
        )

        assert clock.sleeps == [1.0]
        assert len(transport.requests) == 2

    def test_retry_after_beyond_the_budget_is_not_waited_for(self, call, transport, clock):
        transport.reply(rate_limited("30"), json_response(200, SETTINGS))

        with pytest.raises(errors.ErrorResponse) as exc:
            call("settings.get_settings", retries=retry_config(backoff(budget=5000)))

        assert exc.value.status_code == 429
        assert exc.value.headers["retry-after"] == "30"
        assert len(transport.requests) == 1
        assert clock.sleeps == []

    @pytest.mark.parametrize(
        "operation,kwargs",
        [
            ("settings.get_settings", {}),
            (
                "images.upload_image",
                {"request": {"file": {"file_name": "photo.png", "content": b"x"}}},
            ),
        ],
        ids=["get", "post"],
    )
    def test_429_without_retry_after_is_not_retried(
        self, call, transport, clock, operation, kwargs
    ):
        # A quota such as the monthly upload limit: retrying gets the same answer.
        transport.reply(
            json_response(429, error_body("LIMIT_EXCEEDED", "Monthly upload limit reached", 429)),
            json_response(200, SETTINGS),
        )

        with pytest.raises(errors.ErrorResponse) as exc:
            call(operation, **kwargs, retries=retry_config(connection_errors=True))

        assert exc.value.data.error.code == "LIMIT_EXCEEDED"
        assert len(transport.requests) == 1
        assert clock.sleeps == []

    @pytest.mark.parametrize(
        "error",
        [httpx.ConnectError("refused"), httpx.ReadTimeout("slow")],
        ids=["connect", "timeout"],
    )
    def test_retries_connection_errors_when_enabled(self, call, transport, clock, error):
        transport.reply(raise_(error), json_response(200, SETTINGS))

        res = call("settings.get_settings", retries=retry_config(connection_errors=True))

        assert res.settings_response is not None
        assert len(transport.requests) == 2

    def test_connection_errors_are_raised_when_not_enabled(self, call, transport, clock):
        transport.reply(raise_(httpx.ConnectError("refused")))

        with pytest.raises(httpx.ConnectError):
            call("settings.get_settings", retries=retry_config(connection_errors=False))

        assert len(transport.requests) == 1

    def test_connection_error_is_raised_once_the_budget_is_spent(self, call, transport, clock):
        transport.reply(raise_(httpx.ConnectError("refused")))

        with pytest.raises(httpx.ConnectError):
            call(
                "settings.get_settings",
                retries=retry_config(
                    backoff(initial=400, maximum=400, budget=1000), connection_errors=True
                ),
            )

        assert clock.sleeps == pytest.approx([0.4, 0.4, 0.2])
        assert len(transport.requests) == 4

    def test_other_exceptions_are_not_retried(self, call, transport, clock):
        transport.reply(raise_(RuntimeError("boom")))

        with pytest.raises(RuntimeError):
            call("settings.get_settings", retries=retry_config(connection_errors=True))

        assert len(transport.requests) == 1

    def test_no_retry_without_config(self, call, transport, clock):
        transport.reply(json_response(500, error_body("INTERNAL_SERVER_ERROR", "x", 500)))

        with pytest.raises(errors.ErrorResponse):
            call("settings.get_settings")

        assert len(transport.requests) == 1

    def test_strategy_other_than_backoff_sends_once(self, call, transport, clock):
        transport.reply(rate_limited("1"), json_response(200, SETTINGS))

        with pytest.raises(errors.ErrorResponse):
            call("settings.get_settings", retries=RetryConfig("none", backoff(), True))

        assert len(transport.requests) == 1


POST_OPERATIONS = [op for op in OPERATIONS if op[2] == "POST"]

every_post_operation = pytest.mark.parametrize(
    "operation,kwargs,method,path,status,body",
    POST_OPERATIONS,
    ids=[op[0] for op in POST_OPERATIONS],
)


class TestPostRetries:
    """A POST is sent again only when the API cannot have acted on it."""

    @every_post_operation
    @pytest.mark.parametrize("failure", [500, 502, 503, 504])
    def test_server_errors_are_not_retried(
        self, call, transport, clock, operation, kwargs, method, path, status, body, failure
    ):
        # The API can answer 5xx after it stored the image, preset or signed URL.
        transport.reply(
            json_response(failure, error_body("INTERNAL_SERVER_ERROR", "failed", failure)),
            json_response(status, body),
        )

        with pytest.raises(errors.ErrorResponse) as exc:
            call(operation, **kwargs, retries=retry_config(connection_errors=True))

        assert exc.value.status_code == failure
        assert len(transport.requests) == 1

    @every_post_operation
    @pytest.mark.parametrize(
        "error",
        [
            httpx.ConnectError("refused"),
            httpx.ConnectTimeout("connect"),
            httpx.PoolTimeout("pool"),
        ],
        ids=["connect", "connect-timeout", "pool-timeout"],
    )
    def test_retries_failures_before_sending(
        self, call, transport, clock, operation, kwargs, method, path, status, body, error
    ):
        transport.reply(raise_(error), json_response(status, body))

        call(operation, **kwargs, retries=retry_config(connection_errors=True))

        assert len(transport.requests) == 2

    @every_post_operation
    @pytest.mark.parametrize(
        "error",
        [
            httpx.ReadTimeout("slow"),
            httpx.WriteTimeout("slow"),
            httpx.ReadError("connection reset"),
            httpx.RemoteProtocolError("server disconnected"),
        ],
        ids=["read-timeout", "write-timeout", "reset", "protocol"],
    )
    def test_failures_after_sending_are_raised(
        self, call, transport, clock, operation, kwargs, method, path, status, body, error
    ):
        transport.reply(raise_(error), json_response(status, body))

        with pytest.raises(type(error)):
            call(operation, **kwargs, retries=retry_config(connection_errors=True))

        assert len(transport.requests) == 1


class TestClientRetryConfig:
    @pytest.fixture
    def retrying(self, transport):
        client, async_client = transport.client(), transport.async_client()
        sdk = Imgsrc(
            bearer_auth="imgsrc_test",
            server_url=SERVER,
            client=client,
            async_client=async_client,
            retry_config=retry_config(),
        )
        yield sdk
        client.close()
        asyncio.run(async_client.aclose())

    @pytest.mark.parametrize("mode", ["sync", "async"])
    def test_applies_to_every_call(self, retrying, transport, clock, mode):
        transport.reply(rate_limited("1"), json_response(200, SETTINGS))

        Call(retrying, mode)("settings.get_settings")

        assert len(transport.requests) == 2

    @pytest.mark.parametrize("mode", ["sync", "async"])
    def test_none_turns_it_off_for_one_call(self, retrying, transport, clock, mode):
        transport.reply(rate_limited("1"), json_response(200, SETTINGS))

        with pytest.raises(errors.ErrorResponse):
            Call(retrying, mode)("settings.get_settings", retries=None)

        assert len(transport.requests) == 1


class TestTimeouts:
    def test_client_timeout_applies_to_every_part(self, transport):
        client = transport.client()
        sdk = Imgsrc(
            bearer_auth="imgsrc_test", server_url=SERVER, client=client, timeout_ms=1500
        )
        transport.reply(json_response(200, SETTINGS))

        sdk.settings.get_settings()

        assert transport.last.extensions["timeout"] == {
            "connect": 1.5,
            "read": 1.5,
            "write": 1.5,
            "pool": 1.5,
        }
        client.close()

    def test_per_call_timeout_wins(self, call, transport):
        transport.reply(json_response(200, SETTINGS))

        call("settings.get_settings", timeout_ms=250)

        assert transport.last.extensions["timeout"]["read"] == 0.25

    @pytest.mark.parametrize("mode", ["sync", "async"])
    def test_without_timeout_a_supplied_client_keeps_its_own(self, transport, mode):
        client = httpx.Client(transport=httpx.MockTransport(transport.handle), timeout=7)
        async_client = httpx.AsyncClient(
            transport=httpx.MockTransport(transport.handle_async), timeout=7
        )
        sdk = Imgsrc(
            bearer_auth="imgsrc_test",
            server_url=SERVER,
            client=client,
            async_client=async_client,
        )
        transport.reply(json_response(200, SETTINGS))

        Call(sdk, mode)("settings.get_settings")

        assert transport.last.extensions["timeout"]["read"] == 7
        client.close()
        asyncio.run(async_client.aclose())

    def test_clients_the_sdk_creates_have_no_timeout(self):
        config = Imgsrc(bearer_auth="imgsrc_test").sdk_configuration
        assert config.client.timeout == httpx.Timeout(None)
        assert config.async_client.timeout == httpx.Timeout(None)

    def test_timeout_is_raised_unwrapped(self, call, transport):
        transport.reply(raise_(httpx.ReadTimeout("slow")))

        with pytest.raises(httpx.ReadTimeout):
            call("settings.get_settings", timeout_ms=10)


class TestLifecycle:
    def test_resources_are_lazy_and_cached(self):
        sdk = Imgsrc(bearer_auth="imgsrc_test")
        assert "images" not in vars(sdk)
        assert sdk.images is sdk.images
        assert {"images", "presets", "settings", "usage"} <= set(dir(sdk))

    def test_unknown_attribute(self):
        with pytest.raises(AttributeError):
            _ = Imgsrc(bearer_auth="imgsrc_test").nope

    def test_closed_client_raises(self, transport):
        with Imgsrc(bearer_auth="imgsrc_test", server_url=SERVER) as sdk:
            pass
        with pytest.raises(ValueError, match="closed"):
            sdk.settings.get_settings()

    def test_supplied_client_is_not_closed(self, transport):
        client = transport.client()
        with Imgsrc(bearer_auth="imgsrc_test", server_url=SERVER, client=client):
            pass
        assert not client.is_closed

    def test_async_with_closes_the_async_client_it_created(self):
        async def run():
            async with Imgsrc(bearer_auth="imgsrc_test", server_url=SERVER) as sdk:
                owned = sdk.sdk_configuration.async_client
            assert owned.is_closed
            with pytest.raises(ValueError, match="closed"):
                await sdk.settings.get_settings_async()

        asyncio.run(run())

    def test_async_with_leaves_a_supplied_async_client_open(self, transport):
        async_client = transport.async_client()

        async def run():
            async with Imgsrc(
                bearer_auth="imgsrc_test", server_url=SERVER, async_client=async_client
            ):
                pass

        asyncio.run(run())
        assert not async_client.is_closed

    def test_server_url_placeholders(self, transport):
        client = transport.client()
        sdk = Imgsrc(
            bearer_auth="imgsrc_test",
            server_url="http://{env}.test.local",
            url_params={"env": "dev"},
            client=client,
        )
        transport.reply(json_response(200, SETTINGS))

        sdk.settings.get_settings()

        assert transport.last.url == "http://dev.test.local/api/v1/settings"
        client.close()

    def test_debug_logger_gets_each_request_and_response(self, transport, caplog):
        client = transport.client()
        sdk = Imgsrc(
            bearer_auth="imgsrc_test",
            server_url=SERVER,
            client=client,
            debug_logger=logging.getLogger("img_src.test"),
        )
        transport.reply(json_response(200, {**SETTINGS, "message": "Settings updated"}))

        with caplog.at_level(logging.DEBUG, logger="img_src.test"):
            sdk.settings.update_settings(request={"theme": "dark"})

        request_log, response_log = [r.getMessage() for r in caplog.records]
        assert "Method: PUT" in request_log
        assert f"URL: {SERVER}/api/v1/settings" in request_log
        assert '{"theme":"dark"}' in request_log
        assert "Status Code: 200" in response_log
        client.close()


API_KEY = "imgsrc_s3cr3t_k3y"


class TestApiKeyStaysOutOfLogs:
    @pytest.fixture
    def logged(self, transport):
        client, async_client = transport.client(), transport.async_client()
        sdk = Imgsrc(
            bearer_auth=API_KEY,
            server_url=SERVER,
            client=client,
            async_client=async_client,
            debug_logger=logging.getLogger("img_src.test"),
        )
        yield sdk
        client.close()
        asyncio.run(async_client.aclose())

    @pytest.mark.parametrize("mode", ["sync", "async"])
    @pytest.mark.parametrize(
        "status,body",
        [
            (200, {**SETTINGS, "message": "Settings updated"}),
            (401, error_body("UNAUTHORIZED", "Invalid API key", 401)),
        ],
        ids=["success", "error"],
    )
    def test_debug_log_masks_the_authorization_header(
        self, logged, transport, caplog, mode, status, body
    ):
        transport.reply(json_response(status, body))

        with caplog.at_level(logging.DEBUG, logger="img_src.test"):
            try:
                Call(logged, mode)("settings.update_settings", request={"theme": "dark"})
            except errors.ErrorResponse as e:
                assert API_KEY not in str(e) and API_KEY not in repr(e)

        assert transport.last.headers["authorization"] == f"Bearer {API_KEY}"
        request_log, response_log = [r.getMessage() for r in caplog.records]
        assert "'authorization': '[secure]'" in request_log
        assert API_KEY not in request_log
        assert API_KEY not in response_log

    def test_reprs_leave_out_the_api_key(self, logged, transport):
        transport.reply(json_response(200, SETTINGS))

        res = logged.settings.get_settings()

        assert API_KEY not in repr(logged.sdk_configuration)
        assert API_KEY not in repr(res)
        assert API_KEY not in repr(res.http_meta)
