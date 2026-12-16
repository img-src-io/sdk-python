from typing import Mapping, Optional, Union

from img_src import models
from img_src.types import UNSET, OptionalNullable
from img_src.utils.retries import RetryConfig

from .basesdk import BaseSDK, body, parse


class Settings(BaseSDK):
    r"""Account settings of the API key's owner."""

    def get_settings(
        self,
        *,
        retries: OptionalNullable[RetryConfig] = UNSET,
        server_url: Optional[str] = None,
        timeout_ms: Optional[int] = None,
        http_headers: Optional[Mapping[str, str]] = None,
    ) -> models.GetSettingsResponse:
        r"""Get user settings

        :param retries: Override the default retry configuration for this method
        :param server_url: Override the default server URL for this method
        :param timeout_ms: Override the default request timeout configuration for this method in milliseconds
        :param http_headers: Additional headers to set or replace on requests.
        """
        req, res = self._request(
            "GET",
            "/api/v1/settings",
            retries=retries,
            server_url=server_url,
            timeout_ms=timeout_ms,
            http_headers=http_headers,
        )
        return models.GetSettingsResponse(
            settings_response=parse(res, 200, models.SettingsResponse),
            http_meta=models.HTTPMetadata(request=req, response=res),
        )

    async def get_settings_async(
        self,
        *,
        retries: OptionalNullable[RetryConfig] = UNSET,
        server_url: Optional[str] = None,
        timeout_ms: Optional[int] = None,
        http_headers: Optional[Mapping[str, str]] = None,
    ) -> models.GetSettingsResponse:
        r"""Get user settings. Async version of :meth:`get_settings`."""
        req, res = await self._request_async(
            "GET",
            "/api/v1/settings",
            retries=retries,
            server_url=server_url,
            timeout_ms=timeout_ms,
            http_headers=http_headers,
        )
        return models.GetSettingsResponse(
            settings_response=parse(res, 200, models.SettingsResponse),
            http_meta=models.HTTPMetadata(request=req, response=res),
        )

    def update_settings(
        self,
        *,
        request: Union[
            models.UpdateSettingsRequest, models.UpdateSettingsRequestTypedDict
        ],
        retries: OptionalNullable[RetryConfig] = UNSET,
        server_url: Optional[str] = None,
        timeout_ms: Optional[int] = None,
        http_headers: Optional[Mapping[str, str]] = None,
    ) -> models.UpdateSettingsResponse:
        r"""Update user settings

        Only the fields present in ``request`` are changed. ``default_max_width``
        and ``default_max_height`` set to ``None`` clear the value.

        :param request: The fields to change
        :param retries: Override the default retry configuration for this method
        :param server_url: Override the default server URL for this method
        :param timeout_ms: Override the default request timeout configuration for this method in milliseconds
        :param http_headers: Additional headers to set or replace on requests.
        """
        req, res = self._request(
            "PUT",
            "/api/v1/settings",
            json=body(models.UpdateSettingsRequest, request),
            retries=retries,
            server_url=server_url,
            timeout_ms=timeout_ms,
            http_headers=http_headers,
        )
        return models.UpdateSettingsResponse(
            settings_update_response=parse(res, 200, models.SettingsUpdateResponse),
            http_meta=models.HTTPMetadata(request=req, response=res),
        )

    async def update_settings_async(
        self,
        *,
        request: Union[
            models.UpdateSettingsRequest, models.UpdateSettingsRequestTypedDict
        ],
        retries: OptionalNullable[RetryConfig] = UNSET,
        server_url: Optional[str] = None,
        timeout_ms: Optional[int] = None,
        http_headers: Optional[Mapping[str, str]] = None,
    ) -> models.UpdateSettingsResponse:
        r"""Update user settings. Async version of :meth:`update_settings`."""
        req, res = await self._request_async(
            "PUT",
            "/api/v1/settings",
            json=body(models.UpdateSettingsRequest, request),
            retries=retries,
            server_url=server_url,
            timeout_ms=timeout_ms,
            http_headers=http_headers,
        )
        return models.UpdateSettingsResponse(
            settings_update_response=parse(res, 200, models.SettingsUpdateResponse),
            http_meta=models.HTTPMetadata(request=req, response=res),
        )
