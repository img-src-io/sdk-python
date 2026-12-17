"""Settings and Usage: the request each method sends and how it parses responses."""

import pydantic
import pytest

from img_src import models
from tests.conftest import USAGE_RESPONSE, USER_SETTINGS, json_response


class TestGetSettings:
    def test_parses_settings_with_plan(self, call, transport):
        transport.reply(json_response(200, {"settings": USER_SETTINGS}))

        res = call("settings.get_settings")

        assert transport.last.method == "GET"
        assert transport.last.url.path == "/api/v1/settings"
        settings = res.settings_response.settings
        assert settings.plan == "pro"
        assert settings.default_max_width is None
        assert settings.total_uploads == 3


class TestUpdateSettings:
    def test_sends_only_given_fields(self, call, transport):
        transport.reply(
            json_response(200, {"settings": USER_SETTINGS, "message": "Settings updated"})
        )

        res = call("settings.update_settings", request={"default_quality": 75})

        assert transport.last.method == "PUT"
        assert transport.last.url.path == "/api/v1/settings"
        assert transport.last_json() == {"default_quality": 75}
        assert isinstance(res, models.UpdateSettingsResponse)
        assert res.settings_update_response.message == "Settings updated"

    def test_none_clears_max_dimensions(self, call, transport):
        transport.reply(
            json_response(200, {"settings": USER_SETTINGS, "message": "Settings updated"})
        )

        call(
            "settings.update_settings",
            request=models.UpdateSettingsRequest(
                default_max_width=None, theme="light"
            ),
        )

        assert transport.last_json() == {"default_max_width": None, "theme": "light"}

    def test_invalid_request_is_not_sent(self, call, transport):
        with pytest.raises(pydantic.ValidationError):
            call("settings.update_settings", request={"default_quality": "high"})

        assert not transport.requests


class TestGetUsage:
    def test_parses_usage(self, call, transport):
        transport.reply(json_response(200, USAGE_RESPONSE))

        res = call("usage.get_usage")

        assert transport.last.method == "GET"
        assert transport.last.url.path == "/api/v1/usage"
        usage = res.usage_response
        assert usage.subscription_ends_at is None
        assert usage.plan_limits.max_storage_bytes is None
        assert usage.current_period.bandwidth_bytes == 0
        assert usage.credits.transformations == 0

    @pytest.mark.parametrize(
        "status", ["active", "cancelled", "expired", "none", "paused"]
    )
    def test_accepts_every_plan_status(self, call, transport, status):
        transport.reply(json_response(200, {**USAGE_RESPONSE, "plan_status": status}))

        res = call("usage.get_usage")

        assert res.usage_response.plan_status == status
