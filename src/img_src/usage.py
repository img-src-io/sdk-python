from typing import Mapping, Optional

from img_src import models
from img_src.types import UNSET, OptionalNullable
from img_src.utils.retries import RetryConfig

from .basesdk import BaseSDK, parse


class Usage(BaseSDK):
    r"""Plan, limits and consumption for the current billing period."""

    def get_usage(
        self,
        *,
        retries: OptionalNullable[RetryConfig] = UNSET,
        server_url: Optional[str] = None,
        timeout_ms: Optional[int] = None,
        http_headers: Optional[Mapping[str, str]] = None,
    ) -> models.GetUsageResponse:
        r"""Get usage statistics

        :param retries: Override the default retry configuration for this method
        :param server_url: Override the default server URL for this method
        :param timeout_ms: Override the default request timeout configuration for this method in milliseconds
        :param http_headers: Additional headers to set or replace on requests.
        """
        req, res = self._request(
            "GET",
            "/api/v1/usage",
            retries=retries,
            server_url=server_url,
            timeout_ms=timeout_ms,
            http_headers=http_headers,
        )
        return models.GetUsageResponse(
            usage_response=parse(res, 200, models.UsageResponse),
            http_meta=models.HTTPMetadata(request=req, response=res),
        )

    async def get_usage_async(
        self,
        *,
        retries: OptionalNullable[RetryConfig] = UNSET,
        server_url: Optional[str] = None,
        timeout_ms: Optional[int] = None,
        http_headers: Optional[Mapping[str, str]] = None,
    ) -> models.GetUsageResponse:
        r"""Get usage statistics. Async version of :meth:`get_usage`."""
        req, res = await self._request_async(
            "GET",
            "/api/v1/usage",
            retries=retries,
            server_url=server_url,
            timeout_ms=timeout_ms,
            http_headers=http_headers,
        )
        return models.GetUsageResponse(
            usage_response=parse(res, 200, models.UsageResponse),
            http_meta=models.HTTPMetadata(request=req, response=res),
        )
