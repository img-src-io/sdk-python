import importlib
import weakref
from typing import TYPE_CHECKING, Callable, Dict, Optional, Union, cast

import httpx

from img_src.types import UNSET, OptionalNullable

from .basesdk import BaseSDK
from .httpclient import AsyncHttpClient, ClientOwner, HttpClient, close_clients
from .sdkconfiguration import SDKConfiguration
from .utils.logger import Logger, get_default_logger
from .utils.retries import RetryConfig

if TYPE_CHECKING:
    from img_src.images import Images
    from img_src.presets import Presets
    from img_src.settings import Settings
    from img_src.usage import Usage


class Imgsrc(BaseSDK):
    r"""Client for the img-src.io image CDN API.

    Authenticate with an API key (``imgsrc_`` prefix) created at
    https://img-src.io/settings. Resources are loaded on first access:
    ``images``, ``presets`` (Pro), ``settings`` and ``usage``.
    """

    settings: "Settings"
    presets: "Presets"
    usage: "Usage"
    images: "Images"
    _sub_sdk_map = {
        "settings": ("img_src.settings", "Settings"),
        "presets": ("img_src.presets", "Presets"),
        "usage": ("img_src.usage", "Usage"),
        "images": ("img_src.images", "Images"),
    }

    def __init__(
        self,
        bearer_auth: Union[str, Callable[[], str]],
        server_idx: Optional[int] = None,
        server_url: Optional[str] = None,
        url_params: Optional[Dict[str, str]] = None,
        client: Optional[HttpClient] = None,
        async_client: Optional[AsyncHttpClient] = None,
        retry_config: OptionalNullable[RetryConfig] = UNSET,
        timeout_ms: Optional[int] = None,
        debug_logger: Optional[Logger] = None,
    ) -> None:
        r"""Instantiates the SDK configuring it with the provided parameters.

        :param bearer_auth: API key, or a callable that returns one for each request
        :param server_idx: The index of the server to use for all methods
        :param server_url: The server URL to use for all methods
        :param url_params: Values for ``{name}`` placeholders in ``server_url``
        :param client: The HTTP client to use for all synchronous methods
        :param async_client: The Async HTTP client to use for all asynchronous methods
        :param retry_config: The retry configuration to use for all supported methods
        :param timeout_ms: Optional request timeout applied to each operation in milliseconds
        :param debug_logger: Logger that receives each request and response at debug level
        """
        client_supplied = client is not None
        if client is None:
            client = httpx.Client(follow_redirects=True, timeout=None)
        assert isinstance(
            client, HttpClient
        ), "The provided client must implement the HttpClient protocol."

        async_client_supplied = async_client is not None
        if async_client is None:
            async_client = httpx.AsyncClient(follow_redirects=True, timeout=None)
        assert isinstance(
            async_client, AsyncHttpClient
        ), "The provided async_client must implement the AsyncHttpClient protocol."

        if server_url is not None and url_params is not None:
            for name, value in url_params.items():
                server_url = server_url.replace("{" + name + "}", value)

        BaseSDK.__init__(
            self,
            SDKConfiguration(
                client=client,
                client_supplied=client_supplied,
                async_client=async_client,
                async_client_supplied=async_client_supplied,
                security=bearer_auth,
                server_url=server_url,
                server_idx=server_idx or 0,
                retry_config=retry_config,
                timeout_ms=timeout_ms,
                debug_logger=debug_logger or get_default_logger(),
            ),
            parent_ref=self,
        )

        weakref.finalize(
            self,
            close_clients,
            cast(ClientOwner, self.sdk_configuration),
            self.sdk_configuration.client,
            self.sdk_configuration.client_supplied,
            self.sdk_configuration.async_client,
            self.sdk_configuration.async_client_supplied,
        )

    def __getattr__(self, name: str):
        if name not in self._sub_sdk_map:
            raise AttributeError(
                f"'{type(self).__name__}' object has no attribute '{name}'"
            )
        module_path, class_name = self._sub_sdk_map[name]
        klass = getattr(importlib.import_module(module_path), class_name)
        instance = klass(self.sdk_configuration, parent_ref=self)
        setattr(self, name, instance)
        return instance

    def __dir__(self):
        return sorted(set(super().__dir__()) | set(self._sub_sdk_map))

    def __enter__(self):
        return self

    async def __aenter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        if (
            self.sdk_configuration.client is not None
            and not self.sdk_configuration.client_supplied
        ):
            self.sdk_configuration.client.close()
        self.sdk_configuration.client = None

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if (
            self.sdk_configuration.async_client is not None
            and not self.sdk_configuration.async_client_supplied
        ):
            await self.sdk_configuration.async_client.aclose()
        self.sdk_configuration.async_client = None
