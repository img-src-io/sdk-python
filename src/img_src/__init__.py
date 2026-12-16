from ._version import __title__, __user_agent__, __version__
from .sdk import Imgsrc
from .sdkconfiguration import SERVERS, SDKConfiguration
from .utils.retries import BackoffStrategy, RetryConfig

VERSION: str = __version__
USER_AGENT = __user_agent__

__all__ = [
    "BackoffStrategy",
    "Imgsrc",
    "RetryConfig",
    "SDKConfiguration",
    "SERVERS",
    "USER_AGENT",
    "VERSION",
]
