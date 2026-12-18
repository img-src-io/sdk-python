"""Request building, sending, retrying and response parsing shared by every resource."""

from typing import TYPE_CHECKING, Any, Mapping, Optional, Tuple, Type, TypeVar
from urllib.parse import quote

import httpx
import pydantic

from img_src.types import UNSET, OptionalNullable
from img_src.utils.logger import get_body_content
from img_src.utils.retries import RetryConfig, retry, retry_async

from .sdkconfiguration import SDKConfiguration

if TYPE_CHECKING:
    from img_src import errors

M = TypeVar("M", bound=pydantic.BaseModel)


def segment(value: str, *, keep_slashes: bool = False) -> str:
    """Percent-encode one path parameter so it cannot change the request path.

    Empty, ``.`` and ``..`` segments are rejected: URL parsers resolve dot
    segments even when they are percent-encoded, so they would reach another
    route or another file.
    """
    parts = value.split("/") if keep_slashes else [value]
    if any(part in ("", ".", "..") for part in parts):
        raise ValueError(f"Invalid path parameter: {value!r}")
    return "/".join(quote(part, safe="") for part in parts)


def body(model: Type[M], value: Any) -> Any:
    """Validate a request body (model instance or dict) and serialize it for the wire."""
    return model.model_validate(value).model_dump(mode="json", by_alias=True)


def parse(res: httpx.Response, status: int, model: Type[M]) -> M:
    """Return the body of an expected response as ``model``, or raise the API error."""
    if res.status_code != status:
        raise _error(res)
    from img_src import errors  # pylint: disable=import-outside-toplevel

    try:
        return model.model_validate_json(res.text)
    except pydantic.ValidationError as e:
        raise errors.ResponseValidationError(
            "Response validation failed", res, e
        ) from e


def _error(res: httpx.Response) -> "errors.ImgsrcError":
    # Imported here so `import img_src` does not build every model up front;
    # the resources import them on first access.
    from img_src import errors  # pylint: disable=import-outside-toplevel

    if res.is_error:
        try:
            data = errors.ErrorResponseData.model_validate_json(res.text)
        except pydantic.ValidationError:
            return errors.ImgsrcDefaultError("API error occurred", res)
        return errors.ErrorResponse(data, res)
    return errors.ImgsrcDefaultError("Unexpected response received", res)


class BaseSDK:
    sdk_configuration: SDKConfiguration
    parent_ref: Optional[object] = None
    """Reference to the root SDK instance, which keeps it alive while a resource is in use."""

    def __init__(
        self,
        sdk_config: SDKConfiguration,
        parent_ref: Optional[object] = None,
    ) -> None:
        self.sdk_configuration = sdk_config
        self.parent_ref = parent_ref

    def _build_request(
        self,
        client: Any,
        method: str,
        path: str,
        *,
        query: Optional[Mapping[str, Any]] = None,
        json: Any = None,
        data: Optional[Mapping[str, str]] = None,
        files: Any = None,
        server_url: Optional[str],
        timeout_ms: Optional[int],
        http_headers: Optional[Mapping[str, str]],
    ) -> httpx.Request:
        config = self.sdk_configuration
        base_url = (server_url or config.get_server_url()).rstrip("/")
        token = config.security() if callable(config.security) else config.security
        headers = {
            "Accept": "application/json",
            "User-Agent": config.user_agent,
            "Authorization": token
            if token.lower().startswith("bearer ")
            else f"Bearer {token}",
            **(http_headers or {}),
        }
        if timeout_ms is None:
            timeout_ms = config.timeout_ms

        return client.build_request(
            method,
            base_url + path,
            params={k: v for k, v in (query or {}).items() if v is not None},
            json=json,
            data=data,
            files=files,
            headers=headers,
            # Without timeout_ms the client's own timeout applies; passing None
            # here would turn off the timeout of a client the caller configured.
            timeout=timeout_ms / 1000 if timeout_ms is not None else httpx.USE_CLIENT_DEFAULT,
        )

    def _retries(self, retries: OptionalNullable[RetryConfig]) -> Optional[RetryConfig]:
        if retries is UNSET:
            retries = self.sdk_configuration.retry_config
        return retries if isinstance(retries, RetryConfig) else None

    def _log_request(self, req: httpx.Request) -> None:
        self.sdk_configuration.debug_logger.debug(
            "Request:\nMethod: %s\nURL: %s\nHeaders: %s\nBody: %s",
            req.method,
            req.url,
            req.headers,
            get_body_content(req),
        )

    def _log_response(self, res: httpx.Response) -> None:
        self.sdk_configuration.debug_logger.debug(
            "Response:\nStatus Code: %s\nURL: %s\nHeaders: %s\nBody: %s",
            res.status_code,
            res.url,
            res.headers,
            res.text,
        )

    def _request(
        self,
        method: str,
        path: str,
        *,
        retries: OptionalNullable[RetryConfig],
        server_url: Optional[str],
        timeout_ms: Optional[int],
        http_headers: Optional[Mapping[str, str]],
        **content: Any,
    ) -> Tuple[httpx.Request, httpx.Response]:
        client = self.sdk_configuration.client
        if client is None:
            raise ValueError("The SDK client is closed")
        req = self._build_request(
            client,
            method,
            path,
            server_url=server_url,
            timeout_ms=timeout_ms,
            http_headers=http_headers,
            **content,
        )

        def send() -> httpx.Response:
            self._log_request(req)
            res = client.send(req)
            self._log_response(res)
            return res

        retry_config = self._retries(retries)
        res = retry(send, retry_config, method != "POST") if retry_config else send()
        return req, res

    async def _request_async(
        self,
        method: str,
        path: str,
        *,
        retries: OptionalNullable[RetryConfig],
        server_url: Optional[str],
        timeout_ms: Optional[int],
        http_headers: Optional[Mapping[str, str]],
        **content: Any,
    ) -> Tuple[httpx.Request, httpx.Response]:
        client = self.sdk_configuration.async_client
        if client is None:
            raise ValueError("The SDK client is closed")
        req = self._build_request(
            client,
            method,
            path,
            server_url=server_url,
            timeout_ms=timeout_ms,
            http_headers=http_headers,
            **content,
        )

        async def send() -> httpx.Response:
            self._log_request(req)
            res = await client.send(req)
            self._log_response(res)
            return res

        retry_config = self._retries(retries)
        res = await (
            retry_async(send, retry_config, method != "POST") if retry_config else send()
        )
        return req, res
