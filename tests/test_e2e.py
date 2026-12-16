"""End-to-end tests for the img-src Python SDK.

These tests run against a real API server and require:
  - IMGSRC_API_KEY: A valid img-src API key
  - IMGSRC_SERVER_URL: The API server URL (e.g. https://api-dev.img-src.io)
"""

import asyncio
import os
import struct
import time
import uuid
import zlib

import pytest

from img_src import errors
from img_src.sdk import Imgsrc

API_KEY = os.environ.get("IMGSRC_API_KEY", "")
SERVER_URL = os.environ.get("IMGSRC_SERVER_URL", "")

skip_no_api_key = pytest.mark.skipif(
    not API_KEY or not SERVER_URL,
    reason="IMGSRC_API_KEY and IMGSRC_SERVER_URL must be set",
)

# One id per run keeps names and image content unique when runs overlap
# (the API rejects an upload whose bytes it already stores with 409).
RUN_ID = uuid.uuid4().hex[:12]
FOLDER = f"__sdk_e2e_test/python/{RUN_ID}"
FILE_NAME = f"sdk-e2e-{RUN_ID}.png"


def make_png_bytes(
    width: int = 100, height: int = 100, color: tuple = (255, 0, 0), text: str = ""
) -> bytes:
    """Generate a minimal valid PNG file using only stdlib (struct + zlib)."""
    signature = b"\x89PNG\r\n\x1a\n"

    # IHDR
    ihdr_data = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    ihdr = _make_chunk(b"IHDR", ihdr_data)

    # tEXt, which makes the bytes unique without changing the pixels
    extra = _make_chunk(b"tEXt", b"Comment\x00" + text.encode()) if text else b""

    # IDAT
    row = b"\x00" + bytes(color) * width  # filter byte (None), then the pixels
    idat = _make_chunk(b"IDAT", zlib.compress(row * height))

    # IEND
    iend = _make_chunk(b"IEND", b"")

    return signature + ihdr + extra + idat + iend


def _make_chunk(chunk_type: bytes, data: bytes) -> bytes:
    chunk = chunk_type + data
    return struct.pack(">I", len(data)) + chunk + struct.pack(">I", zlib.crc32(chunk) & 0xFFFFFFFF)


def wait_for(fn, timeout: float = 15.0):
    """Call ``fn`` until it returns a truthy value, or return None after ``timeout`` seconds.

    The API is eventually consistent, so a new upload can take a moment to show up
    in list and search. Polling starts fast and backs off to one call per second.
    """
    deadline = time.monotonic() + timeout
    interval = 0.1
    while True:
        result = fn()
        if result or time.monotonic() >= deadline:
            return result or None
        time.sleep(min(interval, max(0.0, deadline - time.monotonic())))
        interval = min(interval * 2, 1.0)


@pytest.fixture(scope="module")
def sdk():
    with Imgsrc(bearer_auth=API_KEY, server_url=SERVER_URL) as s:
        yield s


@pytest.fixture(scope="module")
def uploaded_image(sdk):
    """Upload a test image and return its metadata. Cleaned up after all tests."""
    res = sdk.images.upload_image(
        request={
            "file": {
                "file_name": FILE_NAME,
                "content": make_png_bytes(text=RUN_ID),
                "content_type": "image/png",
            },
            "target_path": FOLDER,
        }
    )
    assert res.upload_response is not None
    image_data = res.upload_response

    yield image_data

    # TestDeleteImage normally deletes it first; only a 404 is expected here.
    try:
        sdk.images.delete_image(id=image_data.id)
    except errors.ErrorResponse as e:
        if e.status_code != 404:
            raise


@skip_no_api_key
class TestSettings:
    def test_get_settings(self, sdk):
        res = sdk.settings.get_settings()
        assert res.settings_response is not None
        settings = res.settings_response.settings
        assert settings.username is not None
        assert len(settings.username) > 0
        assert settings.default_quality > 0


@skip_no_api_key
class TestUsage:
    def test_get_usage(self, sdk):
        res = sdk.usage.get_usage()
        assert res.usage_response is not None
        usage = res.usage_response
        assert usage.plan is not None
        assert usage.total_images >= 0


@skip_no_api_key
class TestUpload:
    def test_upload_image(self, uploaded_image):
        assert uploaded_image.id is not None
        assert len(uploaded_image.id) > 0
        assert uploaded_image.url is not None
        assert uploaded_image.size > 0
        assert uploaded_image.format_ == "png"
        assert uploaded_image.visibility == "public"
        # target_path is a folder: the API appends the uploaded file's name.
        assert uploaded_image.paths == [f"{FOLDER}/{FILE_NAME}"]


@skip_no_api_key
class TestListImages:
    def test_list_images(self, sdk, uploaded_image):
        def listed():
            page = sdk.images.list_images(path=FOLDER).image_list_response
            assert page is not None
            return any(img.id == uploaded_image.id for img in page.images)

        assert wait_for(listed), f"Uploaded image {uploaded_image.id} not listed in {FOLDER}"


@skip_no_api_key
class TestSearchImages:
    def test_search_images(self, sdk, uploaded_image):
        def search():
            res = sdk.images.search_images(q=f"sdk-e2e-{RUN_ID}")
            assert res.search_response is not None
            return next(
                (img for img in res.search_response.results if img.id == uploaded_image.id),
                None,
            )

        found = wait_for(search)
        assert found is not None, f"Uploaded image {uploaded_image.id} not found in search"


@skip_no_api_key
class TestAsync:
    def test_get_image_async(self, uploaded_image):
        async def get():
            async with Imgsrc(bearer_auth=API_KEY, server_url=SERVER_URL) as client:
                return await client.images.get_image_async(id=uploaded_image.id)

        res = asyncio.run(get())
        assert res.metadata_response is not None
        assert res.metadata_response.id == uploaded_image.id


@skip_no_api_key
class TestGetImage:
    def test_get_image(self, sdk, uploaded_image):
        res = sdk.images.get_image(id=uploaded_image.id)
        assert res.metadata_response is not None
        meta = res.metadata_response
        assert meta.id == uploaded_image.id
        assert meta.visibility == "public"


@skip_no_api_key
class TestVisibility:
    def test_update_visibility(self, sdk, uploaded_image):
        try:
            # Change to private
            res = sdk.images.update_visibility(id=uploaded_image.id, visibility="private")
            assert res.update_visibility_response is not None
            assert res.update_visibility_response.visibility == "private"

            # Revert to public
            res = sdk.images.update_visibility(id=uploaded_image.id, visibility="public")
            assert res.update_visibility_response is not None
            assert res.update_visibility_response.visibility == "public"
        except errors.ErrorResponse as e:
            if e.raw_response.status_code == 403:
                pytest.skip("Private images require Pro plan")
            raise


@skip_no_api_key
class TestSignedURL:
    def test_create_signed_url(self, sdk, uploaded_image):
        try:
            res = sdk.images.create_signed_url(id=uploaded_image.id)
            assert res.signed_url_response is not None
            assert res.signed_url_response.signed_url is not None
        except errors.ErrorResponse as e:
            if e.raw_response.status_code == 403:
                pytest.skip("Signed URLs require Pro plan")
            raise


@skip_no_api_key
class TestPresets:
    def test_preset_crud(self, sdk):
        preset_name = f"sdk-e2e-{RUN_ID}"

        # List presets
        try:
            list_res = sdk.presets.list_presets()
            assert list_res.list_presets_response is not None
        except errors.ErrorResponse as e:
            if e.raw_response.status_code == 403:
                pytest.skip("Presets require Pro plan")
            raise

        # Create preset
        create_res = sdk.presets.create_preset(
            request={
                "name": preset_name,
                "params": {"w": 200, "h": 200, "fit": "cover"},
                "description": "E2E test preset",
            }
        )
        assert create_res.preset is not None
        preset_id = create_res.preset.id
        assert preset_id is not None

        try:
            # Get preset
            get_res = sdk.presets.get_preset(id=preset_id)
            assert get_res.preset is not None
            assert get_res.preset.name == preset_name

            # Update preset
            update_res = sdk.presets.update_preset(
                id=preset_id,
                name=preset_name,
                params={"w": 300, "h": 300, "fit": "contain"},
            )
            assert update_res.preset is not None
            assert update_res.preset.params["w"] == 300
        finally:
            # Delete preset
            del_res = sdk.presets.delete_preset(name=preset_name)
            assert del_res.delete_preset_response is not None


@skip_no_api_key
class TestDeleteImage:
    def test_delete_uploaded_image(self, sdk, uploaded_image):
        res = sdk.images.delete_image(id=uploaded_image.id)
        assert res.delete_response is not None


@skip_no_api_key
class TestSettingsUpdate:
    def test_update_and_revert_settings(self, sdk):
        # Get current settings
        current = sdk.settings.get_settings()
        assert current.settings_response is not None
        original_quality = current.settings_response.settings.default_quality

        # Change quality
        new_quality = 75 if original_quality != 75 else 85
        try:
            update_res = sdk.settings.update_settings(
                request={"default_quality": new_quality}
            )
            assert update_res.settings_update_response is not None

            # Verify the change
            verify = sdk.settings.get_settings()
            assert verify.settings_response is not None
            assert verify.settings_response.settings.default_quality == new_quality
        finally:
            # Revert
            sdk.settings.update_settings(
                request={"default_quality": original_quality}
            )

        # Verify revert
        final = sdk.settings.get_settings()
        assert final.settings_response is not None
        assert final.settings_response.settings.default_quality == original_quality
