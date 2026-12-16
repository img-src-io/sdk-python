"""Behaviour shared by every operation: auth, headers, errors, retries and lifecycle."""

import httpx
import pytest

import img_src
from img_src import Imgsrc, errors
from img_src.utils import BackoffStrategy, RetryConfig
from tests.conftest import SERVER, USER_SETTINGS, error_body, json_response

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


class TestRetries:
    @pytest.fixture(autouse=True)
    def no_sleep(self, monkeypatch):
        monkeypatch.setattr("img_src.utils.retries.time.sleep", lambda _: None)

        async def no_async_sleep(_):
            return None

        monkeypatch.setattr("img_src.utils.retries.asyncio.sleep", no_async_sleep)

    def test_retries_429_then_succeeds(self, call, transport):
        transport.reply(
            json_response(
                429, error_body("RATE_LIMIT_EXCEEDED", "slow down", 429), {"Retry-After": "1"}
            ),
            json_response(200, SETTINGS),
        )

        res = call(
            "settings.get_settings",
            retries=RetryConfig("backoff", BackoffStrategy(1, 10, 1.1, 1000), False),
        )

        assert res.settings_response is not None
        assert len(transport.requests) == 2

    def test_no_retry_without_config(self, call, transport):
        transport.reply(json_response(500, error_body("INTERNAL_SERVER_ERROR", "x", 500)))

        with pytest.raises(errors.ErrorResponse):
            call("settings.get_settings")

        assert len(transport.requests) == 1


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
