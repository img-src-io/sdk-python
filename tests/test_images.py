"""Images: the request each method sends and how it parses the API's responses."""

import asyncio
import io
from email.parser import BytesParser
from email.policy import default as email_policy

import httpx
import pytest

from img_src import errors, models
from tests.conftest import (
    LIST_ITEM,
    METADATA_RESPONSE,
    SERVER,
    UPLOAD_RESPONSE,
    error_body,
    json_response,
    list_page,
)


def multipart_parts(request: httpx.Request) -> dict:
    """Map each multipart field name to (filename, content type, payload)."""
    raw = (
        b"Content-Type: " + request.headers["content-type"].encode() + b"\r\n\r\n"
    ) + request.content
    message = BytesParser(policy=email_policy).parsebytes(raw)
    return {
        part.get_param("name", header="content-disposition"): (
            part.get_filename(),
            part["content-type"],
            part.get_payload(decode=True),
        )
        for part in message.iter_parts()
    }


class TestUploadImage:
    def test_sends_file_part_and_folder_fields(self, call, transport):
        transport.reply(json_response(201, UPLOAD_RESPONSE))

        res = call(
            "images.upload_image",
            request={
                "file": {
                    "file_name": "photo.png",
                    "content": b"\x89PNG-data",
                    "content_type": "application/octet-stream",
                },
                "target_path": "blog/2024",
                "visibility": "private",
            },
        )

        req = transport.last
        assert req.method == "POST"
        assert req.url == f"{SERVER}/api/v1/images"
        assert req.headers["content-type"].startswith("multipart/form-data")
        parts = multipart_parts(req)
        # target_path is a folder; the API appends the file part's own name.
        assert parts == {
            "file": ("photo.png", "application/octet-stream", b"\x89PNG-data"),
            "target_path": (None, None, b"blog/2024"),
            "visibility": (None, None, b"private"),
        }
        assert isinstance(res, models.UploadImageResponse)
        upload = res.upload_response
        assert upload is not None
        assert upload.paths == ["blog/2024/photo.png"]
        assert upload.format_ == "png"
        assert upload.links.self_ == "/api/v1/images/a1b2c3d4e5f60718"
        assert upload.available_formats.jxl.endswith(".jxl")
        assert upload.visibility == "public"
        assert res.http_meta is not None and res.http_meta.request is req

    def test_omits_unset_fields_and_streams_files(self, call, transport):
        transport.reply(json_response(201, UPLOAD_RESPONSE))

        call(
            "images.upload_image",
            request=models.UploadImageRequestBody(
                file=models.File(file_name="photo.png", content=io.BytesIO(b"abc"))
            ),
        )

        parts = multipart_parts(transport.last)
        assert set(parts) == {"file"}
        filename, _, payload = parts["file"]
        assert filename == "photo.png"
        assert payload == b"abc"

    def test_duplicate_exposes_existing_image(self, call, transport):
        transport.reply(
            json_response(
                409,
                {
                    **error_body(
                        "DUPLICATE_IMAGE", "Image with same content already exists", 409
                    ),
                    "existing_image": {**UPLOAD_RESPONSE, "is_new": False},
                },
            )
        )

        with pytest.raises(errors.ErrorResponse) as exc:
            call(
                "images.upload_image",
                request={"file": {"file_name": "photo.png", "content": b"x"}},
            )

        assert exc.value.status_code == 409
        assert exc.value.data.error.code == "DUPLICATE_IMAGE"
        existing = exc.value.data.existing_image
        assert existing is not None
        assert existing.id == "a1b2c3d4e5f60718"
        assert existing.is_new is False

    def test_private_on_free_plan_is_an_error_response(self, call, transport):
        transport.reply(
            json_response(
                403, error_body("FORBIDDEN", "Private images require Pro plan", 403)
            )
        )

        with pytest.raises(errors.ErrorResponse) as exc:
            call(
                "images.upload_image",
                request={
                    "file": {"file_name": "photo.png", "content": b"x"},
                    "visibility": "private",
                },
            )

        assert exc.value.status_code == 403
        assert str(exc.value) == "Private images require Pro plan"


class TestListImages:
    def test_filters_by_path_query(self, call, transport):
        transport.reply(json_response(200, list_page(0, 2, has_more=True)))

        res = call("images.list_images", limit=2, offset=0, path="blog")

        req = transport.last
        assert req.method == "GET"
        assert req.url.path == "/api/v1/images"
        assert dict(req.url.params) == {"limit": "2", "offset": "0", "path": "blog"}
        page = res.image_list_response
        assert page is not None
        assert page.has_more is True
        assert page.folders[0].name == "2024"
        assert page.path_filter == "blog"

    def test_sends_no_query_by_default(self, call, transport):
        transport.reply(json_response(200, list_page(0, 1, has_more=False, limit=50)))

        call("images.list_images")

        assert transport.last.url == f"{SERVER}/api/v1/images"

    def test_parses_active_signed_url(self, call, transport):
        page = list_page(0, 0, has_more=False)
        page["images"] = [
            {
                **LIST_ITEM,
                "visibility": "private",
                "active_signed_url": {
                    "signed_url": f"{LIST_ITEM['cdn_url']}?sig=abc",
                    "expires_at": 1765882800,
                },
            }
        ]
        transport.reply(json_response(200, page))

        res = call("images.list_images")

        item = res.image_list_response.images[0]
        assert item.visibility == "private"
        assert item.active_signed_url.expires_at == 1765882800


class TestListImagesPagination:
    def test_next_follows_has_more(self, sdk, transport):
        transport.reply(
            json_response(200, list_page(0, 2, has_more=True)),
            json_response(200, list_page(2, 1, has_more=False)),
        )

        first = sdk.images.list_images(limit=2, path="blog")
        second = first.next()

        assert second is not None
        assert dict(transport.last.url.params) == {
            "limit": "2",
            "offset": "2",
            "path": "blog",
        }
        assert second.next() is None
        assert len(transport.requests) == 2

    def test_full_page_without_has_more_is_last(self, sdk, transport):
        transport.reply(json_response(200, list_page(0, 2, has_more=False)))

        assert sdk.images.list_images(limit=2).next() is None
        assert len(transport.requests) == 1

    def test_async_next(self, sdk, transport):
        transport.reply(
            json_response(200, list_page(0, 2, has_more=True)),
            json_response(200, list_page(2, 1, has_more=False)),
        )

        async def pages():
            first = await sdk.images.list_images_async(limit=2)
            second = await first.next()
            assert second is not None
            assert transport.last.url.params["offset"] == "2"
            assert await second.next() is None

        asyncio.run(pages())


class TestSearchImages:
    def test_sends_q_and_limit(self, call, transport):
        transport.reply(
            json_response(
                200,
                {
                    "results": [LIST_ITEM],
                    "total": 1,
                    "query": "photo",
                },
            )
        )

        res = call("images.search_images", q="photo", limit=5)

        assert transport.last.url.path == "/api/v1/images/search"
        assert dict(transport.last.url.params) == {"q": "photo", "limit": "5"}
        assert res.search_response.results[0].cdn_url == LIST_ITEM["cdn_url"]
        assert res.search_response.query == "photo"


class TestGetImage:
    def test_parses_metadata_response(self, call, transport):
        transport.reply(json_response(200, METADATA_RESPONSE))

        res = call("images.get_image", id="a1b2c3d4e5f60718")

        assert transport.last.method == "GET"
        assert transport.last.url.path == "/api/v1/images/a1b2c3d4e5f60718"
        meta = res.metadata_response
        assert meta.visibility == "private"
        assert meta.metadata.width is None
        assert meta.metadata.dominant_color == "ff5733"
        assert meta.urls.jpeg.endswith(".jpg")
        assert meta.links.delete == "/api/v1/images/a1b2c3d4e5f60718"

    def test_encodes_the_id(self, call, transport):
        transport.reply(json_response(200, METADATA_RESPONSE))

        call("images.get_image", id="../settings")

        assert transport.last.url.raw_path == b"/api/v1/images/..%2Fsettings"

    @pytest.mark.parametrize("bad", ["", ".", ".."])
    def test_rejects_ids_that_change_the_route(self, call, transport, bad):
        with pytest.raises(ValueError):
            call("images.get_image", id=bad)

        assert not transport.requests

    def test_not_found(self, call, transport):
        transport.reply(
            json_response(404, error_body("NOT_FOUND", "Image not found", 404))
        )

        with pytest.raises(errors.ErrorResponse) as exc:
            call("images.get_image", id="a1b2c3d4e5f60718")

        assert exc.value.data.error.code == "NOT_FOUND"


class TestDeleteImage:
    def test_sends_delete(self, call, transport):
        transport.reply(
            json_response(
                200,
                {
                    "success": True,
                    "message": "Image deleted",
                    "deleted_paths": ["blog/2024/photo.png"],
                    "deleted_at": "2026-12-16T10:00:00.000Z",
                },
            )
        )

        res = call("images.delete_image", id="a1b2c3d4e5f60718")

        assert transport.last.method == "DELETE"
        assert transport.last.url.path == "/api/v1/images/a1b2c3d4e5f60718"
        assert res.delete_response.deleted_paths == ["blog/2024/photo.png"]


SIGNED = {
    "signed_url": "https://cdn.img-src.io/john/photo.webp?sig=abc",
    "expires_at": 1765882800,
    "expires_in_seconds": 3600,
}


class TestCreateSignedUrl:
    def test_always_sends_json_body(self, call, transport):
        transport.reply(json_response(200, SIGNED))

        res = call("images.create_signed_url", id="a1b2c3d4e5f60718")

        req = transport.last
        assert req.method == "POST"
        assert req.url.path == "/api/v1/images/a1b2c3d4e5f60718/signed-url"
        assert req.headers["content-type"] == "application/json"
        assert transport.last_json() == {"expires_in_seconds": 3600}
        assert res.signed_url_response.expires_in_seconds == 3600

    def test_custom_lifetime(self, call, transport):
        transport.reply(json_response(200, {**SIGNED, "expires_in_seconds": 604800}))

        call("images.create_signed_url", id="a1b2c3d4e5f60718", expires_in_seconds=604800)

        assert transport.last_json() == {"expires_in_seconds": 604800}


class TestUpdateVisibility:
    def test_success(self, call, transport):
        transport.reply(
            json_response(
                200,
                {
                    "id": "a1b2c3d4e5f60718",
                    "visibility": "private",
                    "message": "Visibility updated to private",
                },
            )
        )

        res = call("images.update_visibility", id="a1b2c3d4e5f60718", visibility="private")

        assert transport.last.method == "PATCH"
        assert transport.last.url.path == "/api/v1/images/a1b2c3d4e5f60718/visibility"
        assert transport.last_json() == {"visibility": "private"}
        assert isinstance(res, models.UpdateVisibilityResponse1)
        assert res.update_visibility_response.visibility == "private"
        assert res.update_visibility_response.message == "Visibility updated to private"

    @pytest.mark.parametrize("status,code", [(401, "UNAUTHORIZED"), (403, "FORBIDDEN"), (404, "NOT_FOUND")])
    def test_errors(self, call, transport, status, code):
        transport.reply(json_response(status, error_body(code, "nope", status)))

        with pytest.raises(errors.ErrorResponse) as exc:
            call("images.update_visibility", id="a1b2c3d4e5f60718", visibility="private")

        assert exc.value.status_code == status
        assert exc.value.data.error.code == code


class TestDeleteImagePath:
    def test_keeps_slashes_in_filepath(self, call, transport):
        transport.reply(
            json_response(
                200,
                {
                    "success": True,
                    "message": "Path deleted",
                    "remaining_paths": [],
                    "image_deleted": True,
                    "deleted_at": "2026-12-16T10:00:00.000Z",
                },
            )
        )

        res = call(
            "images.delete_image_path", username="john", filepath="blog/2024/photo.webp"
        )

        assert transport.last.method == "DELETE"
        assert (
            transport.last.url.raw_path
            == b"/api/v1/images/path/john/blog/2024/photo.webp"
        )
        assert res.path_delete_response.image_deleted is True

    def test_encodes_reserved_characters(self, call, transport):
        transport.reply(
            json_response(
                200,
                {
                    "success": True,
                    "message": "Path deleted",
                    "remaining_paths": ["other.png"],
                    "image_deleted": False,
                    "deleted_at": "2026-12-16T10:00:00.000Z",
                },
            )
        )

        call("images.delete_image_path", username="john", filepath="my photo#1?.webp")

        assert (
            transport.last.url.raw_path
            == b"/api/v1/images/path/john/my%20photo%231%3F.webp"
        )

    @pytest.mark.parametrize(
        "bad", ["../../abc", "x/../photo.webp", "./x.png", "blog//x.png", "/x.png"]
    )
    def test_rejects_filepaths_that_change_the_route(self, call, transport, bad):
        with pytest.raises(ValueError):
            call("images.delete_image_path", username="me", filepath=bad)

        assert not transport.requests

    def test_rejects_a_dot_username(self, call, transport):
        with pytest.raises(ValueError):
            call("images.delete_image_path", username="..", filepath="x.png")

        assert not transport.requests
