from typing import Any, Dict, Mapping, Optional, Union

from img_src import models
from img_src.types import UNSET, Nullable, OptionalNullable
from img_src.utils.retries import RetryConfig

from .basesdk import BaseSDK, body, parse, segment


class Presets(BaseSDK):
    r"""Named transformation presets, used in CDN URLs as ``?p:name``. Requires the Pro plan."""

    def list_presets(
        self,
        *,
        retries: OptionalNullable[RetryConfig] = UNSET,
        server_url: Optional[str] = None,
        timeout_ms: Optional[int] = None,
        http_headers: Optional[Mapping[str, str]] = None,
    ) -> models.ListPresetsResponse1:
        r"""List presets (Pro)

        :param retries: Override the default retry configuration for this method
        :param server_url: Override the default server URL for this method
        :param timeout_ms: Override the default request timeout configuration for this method in milliseconds
        :param http_headers: Additional headers to set or replace on requests.
        """
        req, res = self._request(
            "GET",
            "/api/v1/settings/presets",
            retries=retries,
            server_url=server_url,
            timeout_ms=timeout_ms,
            http_headers=http_headers,
        )
        return models.ListPresetsResponse1(
            list_presets_response=parse(res, 200, models.ListPresetsResponse),
            http_meta=models.HTTPMetadata(request=req, response=res),
        )

    async def list_presets_async(
        self,
        *,
        retries: OptionalNullable[RetryConfig] = UNSET,
        server_url: Optional[str] = None,
        timeout_ms: Optional[int] = None,
        http_headers: Optional[Mapping[str, str]] = None,
    ) -> models.ListPresetsResponse1:
        r"""List presets (Pro). Async version of :meth:`list_presets`."""
        req, res = await self._request_async(
            "GET",
            "/api/v1/settings/presets",
            retries=retries,
            server_url=server_url,
            timeout_ms=timeout_ms,
            http_headers=http_headers,
        )
        return models.ListPresetsResponse1(
            list_presets_response=parse(res, 200, models.ListPresetsResponse),
            http_meta=models.HTTPMetadata(request=req, response=res),
        )

    def create_preset(
        self,
        *,
        request: Union[models.CreatePresetRequest, models.CreatePresetRequestTypedDict],
        retries: OptionalNullable[RetryConfig] = UNSET,
        server_url: Optional[str] = None,
        timeout_ms: Optional[int] = None,
        http_headers: Optional[Mapping[str, str]] = None,
    ) -> models.CreatePresetResponse:
        r"""Create preset (Pro)

        :param request: ``name`` (1-50 characters), ``params`` (non-empty) and optional ``description``
        :param retries: Override the default retry configuration for this method
        :param server_url: Override the default server URL for this method
        :param timeout_ms: Override the default request timeout configuration for this method in milliseconds
        :param http_headers: Additional headers to set or replace on requests.
        """
        req, res = self._request(
            "POST",
            "/api/v1/settings/presets",
            json=body(models.CreatePresetRequest, request),
            retries=retries,
            server_url=server_url,
            timeout_ms=timeout_ms,
            http_headers=http_headers,
        )
        return models.CreatePresetResponse(
            preset=parse(res, 201, models.Preset),
            http_meta=models.HTTPMetadata(request=req, response=res),
        )

    async def create_preset_async(
        self,
        *,
        request: Union[models.CreatePresetRequest, models.CreatePresetRequestTypedDict],
        retries: OptionalNullable[RetryConfig] = UNSET,
        server_url: Optional[str] = None,
        timeout_ms: Optional[int] = None,
        http_headers: Optional[Mapping[str, str]] = None,
    ) -> models.CreatePresetResponse:
        r"""Create preset (Pro). Async version of :meth:`create_preset`."""
        req, res = await self._request_async(
            "POST",
            "/api/v1/settings/presets",
            json=body(models.CreatePresetRequest, request),
            retries=retries,
            server_url=server_url,
            timeout_ms=timeout_ms,
            http_headers=http_headers,
        )
        return models.CreatePresetResponse(
            preset=parse(res, 201, models.Preset),
            http_meta=models.HTTPMetadata(request=req, response=res),
        )

    def get_preset(
        self,
        *,
        id: str,  # pylint: disable=redefined-builtin
        retries: OptionalNullable[RetryConfig] = UNSET,
        server_url: Optional[str] = None,
        timeout_ms: Optional[int] = None,
        http_headers: Optional[Mapping[str, str]] = None,
    ) -> models.GetPresetResponse:
        r"""Get preset (Pro)

        :param id: Preset ID
        :param retries: Override the default retry configuration for this method
        :param server_url: Override the default server URL for this method
        :param timeout_ms: Override the default request timeout configuration for this method in milliseconds
        :param http_headers: Additional headers to set or replace on requests.
        """
        req, res = self._request(
            "GET",
            f"/api/v1/settings/presets/{segment(id)}",
            retries=retries,
            server_url=server_url,
            timeout_ms=timeout_ms,
            http_headers=http_headers,
        )
        return models.GetPresetResponse(
            preset=parse(res, 200, models.Preset),
            http_meta=models.HTTPMetadata(request=req, response=res),
        )

    async def get_preset_async(
        self,
        *,
        id: str,  # pylint: disable=redefined-builtin
        retries: OptionalNullable[RetryConfig] = UNSET,
        server_url: Optional[str] = None,
        timeout_ms: Optional[int] = None,
        http_headers: Optional[Mapping[str, str]] = None,
    ) -> models.GetPresetResponse:
        r"""Get preset (Pro). Async version of :meth:`get_preset`."""
        req, res = await self._request_async(
            "GET",
            f"/api/v1/settings/presets/{segment(id)}",
            retries=retries,
            server_url=server_url,
            timeout_ms=timeout_ms,
            http_headers=http_headers,
        )
        return models.GetPresetResponse(
            preset=parse(res, 200, models.Preset),
            http_meta=models.HTTPMetadata(request=req, response=res),
        )

    def update_preset(
        self,
        *,
        id: str,  # pylint: disable=redefined-builtin
        name: Optional[str] = None,
        description: OptionalNullable[str] = UNSET,
        params: Optional[Dict[str, Nullable[Any]]] = None,
        retries: OptionalNullable[RetryConfig] = UNSET,
        server_url: Optional[str] = None,
        timeout_ms: Optional[int] = None,
        http_headers: Optional[Mapping[str, str]] = None,
    ) -> models.UpdatePresetResponse:
        r"""Update preset (Pro)

        Only the fields you pass are changed.

        :param id: Preset ID
        :param name: New name (1-50 characters)
        :param description: New description (max 200 characters); ``None`` clears it
        :param params: New transformation parameters; replaces the old ones
        :param retries: Override the default retry configuration for this method
        :param server_url: Override the default server URL for this method
        :param timeout_ms: Override the default request timeout configuration for this method in milliseconds
        :param http_headers: Additional headers to set or replace on requests.
        """
        req, res = self._request(
            "PUT",
            f"/api/v1/settings/presets/{segment(id)}",
            json=body(
                models.UpdatePresetRequest,
                {"name": name, "description": description, "params": params},
            ),
            retries=retries,
            server_url=server_url,
            timeout_ms=timeout_ms,
            http_headers=http_headers,
        )
        return models.UpdatePresetResponse(
            preset=parse(res, 200, models.Preset),
            http_meta=models.HTTPMetadata(request=req, response=res),
        )

    async def update_preset_async(
        self,
        *,
        id: str,  # pylint: disable=redefined-builtin
        name: Optional[str] = None,
        description: OptionalNullable[str] = UNSET,
        params: Optional[Dict[str, Nullable[Any]]] = None,
        retries: OptionalNullable[RetryConfig] = UNSET,
        server_url: Optional[str] = None,
        timeout_ms: Optional[int] = None,
        http_headers: Optional[Mapping[str, str]] = None,
    ) -> models.UpdatePresetResponse:
        r"""Update preset (Pro). Async version of :meth:`update_preset`."""
        req, res = await self._request_async(
            "PUT",
            f"/api/v1/settings/presets/{segment(id)}",
            json=body(
                models.UpdatePresetRequest,
                {"name": name, "description": description, "params": params},
            ),
            retries=retries,
            server_url=server_url,
            timeout_ms=timeout_ms,
            http_headers=http_headers,
        )
        return models.UpdatePresetResponse(
            preset=parse(res, 200, models.Preset),
            http_meta=models.HTTPMetadata(request=req, response=res),
        )

    def delete_preset(
        self,
        *,
        name: str,
        retries: OptionalNullable[RetryConfig] = UNSET,
        server_url: Optional[str] = None,
        timeout_ms: Optional[int] = None,
        http_headers: Optional[Mapping[str, str]] = None,
    ) -> models.DeletePresetResponse1:
        r"""Delete preset (Pro)

        Unlike the other preset operations, this one takes the preset's name, not its ID.

        :param name: Preset name
        :param retries: Override the default retry configuration for this method
        :param server_url: Override the default server URL for this method
        :param timeout_ms: Override the default request timeout configuration for this method in milliseconds
        :param http_headers: Additional headers to set or replace on requests.
        """
        req, res = self._request(
            "DELETE",
            f"/api/v1/settings/presets/{segment(name)}",
            retries=retries,
            server_url=server_url,
            timeout_ms=timeout_ms,
            http_headers=http_headers,
        )
        return models.DeletePresetResponse1(
            delete_preset_response=parse(res, 200, models.DeletePresetResponse),
            http_meta=models.HTTPMetadata(request=req, response=res),
        )

    async def delete_preset_async(
        self,
        *,
        name: str,
        retries: OptionalNullable[RetryConfig] = UNSET,
        server_url: Optional[str] = None,
        timeout_ms: Optional[int] = None,
        http_headers: Optional[Mapping[str, str]] = None,
    ) -> models.DeletePresetResponse1:
        r"""Delete preset (Pro). Async version of :meth:`delete_preset`."""
        req, res = await self._request_async(
            "DELETE",
            f"/api/v1/settings/presets/{segment(name)}",
            retries=retries,
            server_url=server_url,
            timeout_ms=timeout_ms,
            http_headers=http_headers,
        )
        return models.DeletePresetResponse1(
            delete_preset_response=parse(res, 200, models.DeletePresetResponse),
            http_meta=models.HTTPMetadata(request=req, response=res),
        )
