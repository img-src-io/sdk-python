from dataclasses import dataclass, field
from typing import Callable, Optional, Union

from ._version import __user_agent__
from .httpclient import AsyncHttpClient, HttpClient
from .types import UNSET, OptionalNullable
from .utils.logger import Logger
from .utils.retries import RetryConfig

SERVERS = [
    "https://api.img-src.io",  # Production
]
"""Contains the list of servers available to the SDK"""


@dataclass
class SDKConfiguration:
    client: Union[HttpClient, None]
    client_supplied: bool
    async_client: Union[AsyncHttpClient, None]
    async_client_supplied: bool
    debug_logger: Logger
    security: Union[str, Callable[[], str]] = field(repr=False)
    """API key (``imgsrc_...``), or a callable that returns one per request.

    Left out of ``repr()`` so logging the configuration never prints the key."""
    server_url: Optional[str] = None
    server_idx: int = 0
    user_agent: str = __user_agent__
    retry_config: OptionalNullable[RetryConfig] = field(default_factory=lambda: UNSET)
    timeout_ms: Optional[int] = None

    def get_server_url(self) -> str:
        return self.server_url or SERVERS[self.server_idx]
