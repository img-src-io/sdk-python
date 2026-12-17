"""Presets: the request each method sends and how it parses the API's responses."""

import pydantic
import pytest

from img_src import errors, models
from tests.conftest import PRESET, error_body, json_response


class TestListPresets:
    def test_parses_list(self, call, transport):
        transport.reply(json_response(200, {"presets": [PRESET], "total": 1}))

        res = call("presets.list_presets")

        assert transport.last.method == "GET"
        assert transport.last.url.path == "/api/v1/settings/presets"
        assert res.list_presets_response.presets[0].description is None
        assert res.list_presets_response.total == 1

    def test_free_plan_is_an_error_response(self, call, transport):
        transport.reply(
            json_response(
                403, error_body("PRO_REQUIRED", "Presets are a Pro feature.", 403)
            )
        )

        with pytest.raises(errors.ErrorResponse) as exc:
            call("presets.list_presets")

        assert exc.value.data.error.code == "PRO_REQUIRED"


class TestCreatePreset:
    def test_omits_missing_description(self, call, transport):
        transport.reply(json_response(201, PRESET))

        res = call(
            "presets.create_preset",
            request={"name": "thumbnail", "params": {"w": 200, "fit": "cover"}},
        )

        assert transport.last.method == "POST"
        assert transport.last.url.path == "/api/v1/settings/presets"
        assert transport.last_json() == {
            "name": "thumbnail",
            "params": {"w": 200, "fit": "cover"},
        }
        assert isinstance(res, models.CreatePresetResponse)
        assert res.preset.id == "preset_abc123"

    def test_sends_description(self, call, transport):
        transport.reply(json_response(201, {**PRESET, "description": "Small"}))

        call(
            "presets.create_preset",
            request=models.CreatePresetRequest(
                name="thumbnail", params={"w": 200}, description="Small"
            ),
        )

        assert transport.last_json()["description"] == "Small"

    def test_duplicate_name(self, call, transport):
        transport.reply(
            json_response(409, error_body("CONFLICT", "Preset name already exists", 409))
        )

        with pytest.raises(errors.ErrorResponse) as exc:
            call(
                "presets.create_preset",
                request={"name": "thumbnail", "params": {"w": 200}},
            )

        assert exc.value.status_code == 409
        assert exc.value.data.error.code == "CONFLICT"

    def test_invalid_request_is_not_sent(self, call, transport):
        with pytest.raises(pydantic.ValidationError):
            call("presets.create_preset", request={"params": {"w": 200}})

        assert not transport.requests


class TestGetPreset:
    def test_uses_id(self, call, transport):
        transport.reply(json_response(200, PRESET))

        res = call("presets.get_preset", id="preset_abc123")

        assert transport.last.url.path == "/api/v1/settings/presets/preset_abc123"
        assert res.preset.name == "thumbnail"


class TestUpdatePreset:
    def test_sends_only_given_fields(self, call, transport):
        transport.reply(json_response(200, PRESET))

        call("presets.update_preset", id="preset_abc123", params={"w": 300})

        assert transport.last.method == "PUT"
        assert transport.last.url.path == "/api/v1/settings/presets/preset_abc123"
        assert transport.last_json() == {"params": {"w": 300}}

    def test_none_description_clears_it(self, call, transport):
        transport.reply(json_response(200, PRESET))

        call("presets.update_preset", id="preset_abc123", name="thumb", description=None)

        assert transport.last_json() == {"name": "thumb", "description": None}

    def test_name_conflict(self, call, transport):
        transport.reply(
            json_response(409, error_body("CONFLICT", "Preset name already exists", 409))
        )

        with pytest.raises(errors.ErrorResponse) as exc:
            call("presets.update_preset", id="preset_abc123", name="taken")

        assert exc.value.status_code == 409


class TestDeletePreset:
    def test_uses_name_not_id(self, call, transport):
        transport.reply(
            json_response(200, {"success": True, "message": "Preset has been deleted"})
        )

        res = call("presets.delete_preset", name="my preset")

        assert transport.last.method == "DELETE"
        assert transport.last.url.raw_path == b"/api/v1/settings/presets/my%20preset"
        assert isinstance(res, models.DeletePresetResponse1)
        assert res.delete_preset_response.success is True

    def test_not_found(self, call, transport):
        transport.reply(
            json_response(404, error_body("NOT_FOUND", "Preset not found", 404))
        )

        with pytest.raises(errors.ErrorResponse):
            call("presets.delete_preset", name="nonexistent")
