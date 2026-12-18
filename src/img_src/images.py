from typing import Any, Dict, Mapping, Optional, Union

from img_src import models
from img_src.types import UNSET, OptionalNullable
from img_src.utils.retries import RetryConfig

from .basesdk import BaseSDK, parse, segment


def _upload_form(
    request: Union[
        models.UploadImageRequestBody, models.UploadImageRequestBodyTypedDict
    ],
) -> Dict[str, Any]:
    body = models.UploadImageRequestBody.model_validate(request)
    file = body.file
    part: Any = (file.file_name, file.content)
    if file.content_type is not None:
        part = (*part, file.content_type)
    fields = {"target_path": body.target_path, "visibility": body.visibility}
    return {
        "files": {"file": part},
        "data": {k: v for k, v in fields.items() if v is not None},
    }


class Images(BaseSDK):
    r"""Upload, list, search, inspect and delete images."""

    def upload_image(
        self,
        *,
        request: Union[
            models.UploadImageRequestBody, models.UploadImageRequestBodyTypedDict
        ],
        retries: OptionalNullable[RetryConfig] = UNSET,
        server_url: Optional[str] = None,
        timeout_ms: Optional[int] = None,
        http_headers: Optional[Mapping[str, str]] = None,
    ) -> models.UploadImageResponse:
        r"""Upload image

        Uploads ``request.file`` as multipart/form-data. The image is stored at
        ``{target_path}/{file_name}``: ``target_path`` is a folder and the API
        appends the file's own name. Uploading content that already exists raises
        :class:`img_src.errors.ErrorResponse` with status 409, and
        ``err.data.existing_image`` describes the stored image.

        :param request: ``file`` (required), ``target_path`` and ``visibility``
        :param retries: Override the default retry configuration for this method
        :param server_url: Override the default server URL for this method
        :param timeout_ms: Override the default request timeout configuration for this method in milliseconds
        :param http_headers: Additional headers to set or replace on requests.
        """
        req, res = self._request(
            "POST",
            "/api/v1/images",
            **_upload_form(request),
            retries=retries,
            server_url=server_url,
            timeout_ms=timeout_ms,
            http_headers=http_headers,
        )
        return models.UploadImageResponse(
            upload_response=parse(res, 201, models.UploadResponse),
            http_meta=models.HTTPMetadata(request=req, response=res),
        )

    async def upload_image_async(
        self,
        *,
        request: Union[
            models.UploadImageRequestBody, models.UploadImageRequestBodyTypedDict
        ],
        retries: OptionalNullable[RetryConfig] = UNSET,
        server_url: Optional[str] = None,
        timeout_ms: Optional[int] = None,
        http_headers: Optional[Mapping[str, str]] = None,
    ) -> models.UploadImageResponse:
        r"""Upload image. Async version of :meth:`upload_image`."""
        req, res = await self._request_async(
            "POST",
            "/api/v1/images",
            **_upload_form(request),
            retries=retries,
            server_url=server_url,
            timeout_ms=timeout_ms,
            http_headers=http_headers,
        )
        return models.UploadImageResponse(
            upload_response=parse(res, 201, models.UploadResponse),
            http_meta=models.HTTPMetadata(request=req, response=res),
        )

    def list_images(
        self,
        *,
        limit: Optional[int] = None,
        offset: Optional[int] = None,
        path: Optional[str] = None,
        retries: OptionalNullable[RetryConfig] = UNSET,
        server_url: Optional[str] = None,
        timeout_ms: Optional[int] = None,
        http_headers: Optional[Mapping[str, str]] = None,
    ) -> models.SyncListImagesResponse:
        r"""List images

        Lists the images directly inside ``path`` and the folders below it.
        Call ``next()`` on the result to fetch the following page; it returns
        ``None`` after the last page.

        :param limit: Images per page, 1-100 (API default 50)
        :param offset: Number of images to skip (API default 0)
        :param path: Folder to list, e.g. ``blog/2024``; the root when omitted
        :param retries: Override the default retry configuration for this method
        :param server_url: Override the default server URL for this method
        :param timeout_ms: Override the default request timeout configuration for this method in milliseconds
        :param http_headers: Additional headers to set or replace on requests.
        """
        req, res = self._request(
            "GET",
            "/api/v1/images",
            query={"limit": limit, "offset": offset, "path": path},
            retries=retries,
            server_url=server_url,
            timeout_ms=timeout_ms,
            http_headers=http_headers,
        )
        page = parse(res, 200, models.ImageListResponse)

        def next_page() -> Optional[models.SyncListImagesResponse]:
            if not page.has_more or not page.images:
                return None
            return self.list_images(
                limit=limit,
                offset=page.offset + len(page.images),
                path=path,
                retries=retries,
                server_url=server_url,
                timeout_ms=timeout_ms,
                http_headers=http_headers,
            )

        return models.SyncListImagesResponse(
            image_list_response=page,
            http_meta=models.HTTPMetadata(request=req, response=res),
            next=next_page,
        )

    async def list_images_async(
        self,
        *,
        limit: Optional[int] = None,
        offset: Optional[int] = None,
        path: Optional[str] = None,
        retries: OptionalNullable[RetryConfig] = UNSET,
        server_url: Optional[str] = None,
        timeout_ms: Optional[int] = None,
        http_headers: Optional[Mapping[str, str]] = None,
    ) -> models.AsyncListImagesResponse:
        r"""List images. Async version of :meth:`list_images`; ``await res.next()``."""
        req, res = await self._request_async(
            "GET",
            "/api/v1/images",
            query={"limit": limit, "offset": offset, "path": path},
            retries=retries,
            server_url=server_url,
            timeout_ms=timeout_ms,
            http_headers=http_headers,
        )
        page = parse(res, 200, models.ImageListResponse)

        async def next_page() -> Optional[models.AsyncListImagesResponse]:
            if not page.has_more or not page.images:
                return None
            return await self.list_images_async(
                limit=limit,
                offset=page.offset + len(page.images),
                path=path,
                retries=retries,
                server_url=server_url,
                timeout_ms=timeout_ms,
                http_headers=http_headers,
            )

        return models.AsyncListImagesResponse(
            image_list_response=page,
            http_meta=models.HTTPMetadata(request=req, response=res),
            next=next_page,
        )

    def search_images(
        self,
        *,
        q: str,
        limit: Optional[int] = None,
        retries: OptionalNullable[RetryConfig] = UNSET,
        server_url: Optional[str] = None,
        timeout_ms: Optional[int] = None,
        http_headers: Optional[Mapping[str, str]] = None,
    ) -> models.SearchImagesResponse:
        r"""Search images

        Finds images whose original file name contains ``q`` (case-insensitive).

        :param q: Search text, 1-100 characters
        :param limit: Maximum results, 1-100 (API default 20)
        :param retries: Override the default retry configuration for this method
        :param server_url: Override the default server URL for this method
        :param timeout_ms: Override the default request timeout configuration for this method in milliseconds
        :param http_headers: Additional headers to set or replace on requests.
        """
        req, res = self._request(
            "GET",
            "/api/v1/images/search",
            query={"q": q, "limit": limit},
            retries=retries,
            server_url=server_url,
            timeout_ms=timeout_ms,
            http_headers=http_headers,
        )
        return models.SearchImagesResponse(
            search_response=parse(res, 200, models.SearchResponse),
            http_meta=models.HTTPMetadata(request=req, response=res),
        )

    async def search_images_async(
        self,
        *,
        q: str,
        limit: Optional[int] = None,
        retries: OptionalNullable[RetryConfig] = UNSET,
        server_url: Optional[str] = None,
        timeout_ms: Optional[int] = None,
        http_headers: Optional[Mapping[str, str]] = None,
    ) -> models.SearchImagesResponse:
        r"""Search images. Async version of :meth:`search_images`."""
        req, res = await self._request_async(
            "GET",
            "/api/v1/images/search",
            query={"q": q, "limit": limit},
            retries=retries,
            server_url=server_url,
            timeout_ms=timeout_ms,
            http_headers=http_headers,
        )
        return models.SearchImagesResponse(
            search_response=parse(res, 200, models.SearchResponse),
            http_meta=models.HTTPMetadata(request=req, response=res),
        )

    def get_image(
        self,
        *,
        id: str,  # pylint: disable=redefined-builtin
        retries: OptionalNullable[RetryConfig] = UNSET,
        server_url: Optional[str] = None,
        timeout_ms: Optional[int] = None,
        http_headers: Optional[Mapping[str, str]] = None,
    ) -> models.GetImageResponse:
        r"""Get image metadata

        :param id: Image ID (16 characters)
        :param retries: Override the default retry configuration for this method
        :param server_url: Override the default server URL for this method
        :param timeout_ms: Override the default request timeout configuration for this method in milliseconds
        :param http_headers: Additional headers to set or replace on requests.
        """
        req, res = self._request(
            "GET",
            f"/api/v1/images/{segment(id)}",
            retries=retries,
            server_url=server_url,
            timeout_ms=timeout_ms,
            http_headers=http_headers,
        )
        return models.GetImageResponse(
            metadata_response=parse(res, 200, models.MetadataResponse),
            http_meta=models.HTTPMetadata(request=req, response=res),
        )

    async def get_image_async(
        self,
        *,
        id: str,  # pylint: disable=redefined-builtin
        retries: OptionalNullable[RetryConfig] = UNSET,
        server_url: Optional[str] = None,
        timeout_ms: Optional[int] = None,
        http_headers: Optional[Mapping[str, str]] = None,
    ) -> models.GetImageResponse:
        r"""Get image metadata. Async version of :meth:`get_image`."""
        req, res = await self._request_async(
            "GET",
            f"/api/v1/images/{segment(id)}",
            retries=retries,
            server_url=server_url,
            timeout_ms=timeout_ms,
            http_headers=http_headers,
        )
        return models.GetImageResponse(
            metadata_response=parse(res, 200, models.MetadataResponse),
            http_meta=models.HTTPMetadata(request=req, response=res),
        )

    def delete_image(
        self,
        *,
        id: str,  # pylint: disable=redefined-builtin
        retries: OptionalNullable[RetryConfig] = UNSET,
        server_url: Optional[str] = None,
        timeout_ms: Optional[int] = None,
        http_headers: Optional[Mapping[str, str]] = None,
    ) -> models.DeleteImageResponse:
        r"""Delete image

        Deletes the image and every path that points to it.

        :param id: Image ID (16 characters)
        :param retries: Override the default retry configuration for this method
        :param server_url: Override the default server URL for this method
        :param timeout_ms: Override the default request timeout configuration for this method in milliseconds
        :param http_headers: Additional headers to set or replace on requests.
        """
        req, res = self._request(
            "DELETE",
            f"/api/v1/images/{segment(id)}",
            retries=retries,
            server_url=server_url,
            timeout_ms=timeout_ms,
            http_headers=http_headers,
        )
        return models.DeleteImageResponse(
            delete_response=parse(res, 200, models.DeleteResponse),
            http_meta=models.HTTPMetadata(request=req, response=res),
        )

    async def delete_image_async(
        self,
        *,
        id: str,  # pylint: disable=redefined-builtin
        retries: OptionalNullable[RetryConfig] = UNSET,
        server_url: Optional[str] = None,
        timeout_ms: Optional[int] = None,
        http_headers: Optional[Mapping[str, str]] = None,
    ) -> models.DeleteImageResponse:
        r"""Delete image. Async version of :meth:`delete_image`."""
        req, res = await self._request_async(
            "DELETE",
            f"/api/v1/images/{segment(id)}",
            retries=retries,
            server_url=server_url,
            timeout_ms=timeout_ms,
            http_headers=http_headers,
        )
        return models.DeleteImageResponse(
            delete_response=parse(res, 200, models.DeleteResponse),
            http_meta=models.HTTPMetadata(request=req, response=res),
        )

    def create_signed_url(
        self,
        *,
        id: str,  # pylint: disable=redefined-builtin
        expires_in_seconds: int = 3600,
        retries: OptionalNullable[RetryConfig] = UNSET,
        server_url: Optional[str] = None,
        timeout_ms: Optional[int] = None,
        http_headers: Optional[Mapping[str, str]] = None,
    ) -> models.CreateSignedURLResponse:
        r"""Create signed URL (Pro)

        Creates a time-limited URL for a private image. Transformation
        parameters such as ``?w=800`` can be appended to the returned URL.

        :param id: Image ID (16 characters)
        :param expires_in_seconds: Lifetime in seconds, 60-604800 (7 days)
        :param retries: Override the default retry configuration for this method
        :param server_url: Override the default server URL for this method
        :param timeout_ms: Override the default request timeout configuration for this method in milliseconds
        :param http_headers: Additional headers to set or replace on requests.
        """
        req, res = self._request(
            "POST",
            f"/api/v1/images/{segment(id)}/signed-url",
            json={"expires_in_seconds": expires_in_seconds},
            retries=retries,
            server_url=server_url,
            timeout_ms=timeout_ms,
            http_headers=http_headers,
        )
        return models.CreateSignedURLResponse(
            signed_url_response=parse(res, 200, models.SignedURLResponse),
            http_meta=models.HTTPMetadata(request=req, response=res),
        )

    async def create_signed_url_async(
        self,
        *,
        id: str,  # pylint: disable=redefined-builtin
        expires_in_seconds: int = 3600,
        retries: OptionalNullable[RetryConfig] = UNSET,
        server_url: Optional[str] = None,
        timeout_ms: Optional[int] = None,
        http_headers: Optional[Mapping[str, str]] = None,
    ) -> models.CreateSignedURLResponse:
        r"""Create signed URL (Pro). Async version of :meth:`create_signed_url`."""
        req, res = await self._request_async(
            "POST",
            f"/api/v1/images/{segment(id)}/signed-url",
            json={"expires_in_seconds": expires_in_seconds},
            retries=retries,
            server_url=server_url,
            timeout_ms=timeout_ms,
            http_headers=http_headers,
        )
        return models.CreateSignedURLResponse(
            signed_url_response=parse(res, 200, models.SignedURLResponse),
            http_meta=models.HTTPMetadata(request=req, response=res),
        )

    def update_visibility(
        self,
        *,
        id: str,  # pylint: disable=redefined-builtin
        visibility: models.Visibility,
        retries: OptionalNullable[RetryConfig] = UNSET,
        server_url: Optional[str] = None,
        timeout_ms: Optional[int] = None,
        http_headers: Optional[Mapping[str, str]] = None,
    ) -> models.UpdateVisibilityResponse1:
        r"""Update image visibility

        Making an image ``private`` requires the Pro plan.

        :param id: Image ID (16 characters)
        :param visibility: ``public`` or ``private``
        :param retries: Override the default retry configuration for this method
        :param server_url: Override the default server URL for this method
        :param timeout_ms: Override the default request timeout configuration for this method in milliseconds
        :param http_headers: Additional headers to set or replace on requests.
        """
        req, res = self._request(
            "PATCH",
            f"/api/v1/images/{segment(id)}/visibility",
            json={"visibility": visibility},
            retries=retries,
            server_url=server_url,
            timeout_ms=timeout_ms,
            http_headers=http_headers,
        )
        return models.UpdateVisibilityResponse1(
            update_visibility_response=parse(res, 200, models.UpdateVisibilityResponse),
            http_meta=models.HTTPMetadata(request=req, response=res),
        )

    async def update_visibility_async(
        self,
        *,
        id: str,  # pylint: disable=redefined-builtin
        visibility: models.Visibility,
        retries: OptionalNullable[RetryConfig] = UNSET,
        server_url: Optional[str] = None,
        timeout_ms: Optional[int] = None,
        http_headers: Optional[Mapping[str, str]] = None,
    ) -> models.UpdateVisibilityResponse1:
        r"""Update image visibility. Async version of :meth:`update_visibility`."""
        req, res = await self._request_async(
            "PATCH",
            f"/api/v1/images/{segment(id)}/visibility",
            json={"visibility": visibility},
            retries=retries,
            server_url=server_url,
            timeout_ms=timeout_ms,
            http_headers=http_headers,
        )
        return models.UpdateVisibilityResponse1(
            update_visibility_response=parse(res, 200, models.UpdateVisibilityResponse),
            http_meta=models.HTTPMetadata(request=req, response=res),
        )

    def delete_image_path(
        self,
        *,
        username: str,
        filepath: str,
        retries: OptionalNullable[RetryConfig] = UNSET,
        server_url: Optional[str] = None,
        timeout_ms: Optional[int] = None,
        http_headers: Optional[Mapping[str, str]] = None,
    ) -> models.DeleteImagePathResponse:
        r"""Delete image path

        Removes one path from an image. Removing the last path deletes the image.

        :param username: Your username; any other username is refused with 403
        :param filepath: Path to remove, e.g. ``blog/2024/photo.webp``; slashes are kept
        :param retries: Override the default retry configuration for this method
        :param server_url: Override the default server URL for this method
        :param timeout_ms: Override the default request timeout configuration for this method in milliseconds
        :param http_headers: Additional headers to set or replace on requests.
        """
        req, res = self._request(
            "DELETE",
            f"/api/v1/images/path/{segment(username)}/{segment(filepath, keep_slashes=True)}",
            retries=retries,
            server_url=server_url,
            timeout_ms=timeout_ms,
            http_headers=http_headers,
        )
        return models.DeleteImagePathResponse(
            path_delete_response=parse(res, 200, models.PathDeleteResponse),
            http_meta=models.HTTPMetadata(request=req, response=res),
        )

    async def delete_image_path_async(
        self,
        *,
        username: str,
        filepath: str,
        retries: OptionalNullable[RetryConfig] = UNSET,
        server_url: Optional[str] = None,
        timeout_ms: Optional[int] = None,
        http_headers: Optional[Mapping[str, str]] = None,
    ) -> models.DeleteImagePathResponse:
        r"""Delete image path. Async version of :meth:`delete_image_path`."""
        req, res = await self._request_async(
            "DELETE",
            f"/api/v1/images/path/{segment(username)}/{segment(filepath, keep_slashes=True)}",
            retries=retries,
            server_url=server_url,
            timeout_ms=timeout_ms,
            http_headers=http_headers,
        )
        return models.DeleteImagePathResponse(
            path_delete_response=parse(res, 200, models.PathDeleteResponse),
            http_meta=models.HTTPMetadata(request=req, response=res),
        )
