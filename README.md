# img-src

Python SDK for the [img-src.io](https://img-src.io) image CDN API.

[![PyPI](https://img.shields.io/pypi/v/img-src?style=for-the-badge&labelColor=eff6ff&color=3b5bdb)](https://pypi.org/project/img-src/)
[![License: MIT](https://img.shields.io/badge/LICENSE_//_MIT-3b5bdb?style=for-the-badge&labelColor=eff6ff)](https://opensource.org/licenses/MIT)

Upload images, organize them in folders, and serve them through the CDN with
URL-based resizing and format conversion (WebP, AVIF, JPEG, PNG, JPEG XL).
The SDK has a synchronous and an asynchronous method for every operation.

## Installation

Requires Python 3.10 or later.

```bash
pip install img-src
# or
uv add img-src
```

## Quick start

Create an API key (it starts with `imgsrc_`) at <https://img-src.io/settings>.

```python
import os

from img_src import Imgsrc

with Imgsrc(bearer_auth=os.environ["IMGSRC_API_KEY"]) as client:
    with open("photo.jpg", "rb") as f:
        res = client.images.upload_image(
            request={
                "file": {"file_name": "photo.jpg", "content": f},
                "target_path": "blog/2024",
            }
        )

    image = res.upload_response
    print(image.id, image.paths)  # ... ['blog/2024/photo.jpg']
    print(image.available_formats.webp)
```

The uploaded image is then available on the CDN with transformations, for example
`https://img-src.io/i/<username>/blog/2024/photo.webp?w=800&h=600&fit=cover&q=85`.

Every method returns a response object. The parsed body is in a field named after
the schema (`upload_response`, `image_list_response`, `settings_response`, ...),
and `http_meta.request` / `http_meta.response` hold the raw httpx objects.

### Async

Each method has an `_async` twin:

```python
import asyncio
import os

from img_src import Imgsrc


async def main() -> None:
    async with Imgsrc(bearer_auth=os.environ["IMGSRC_API_KEY"]) as client:
        res = await client.usage.get_usage_async()
        print(res.usage_response.current_period.uploads)


asyncio.run(main())
```

## Operations

| Resource | Method | API |
| --- | --- | --- |
| `images` | `upload_image(request=...)` | `POST /api/v1/images` |
| | `list_images(limit=, offset=, path=)` | `GET /api/v1/images` |
| | `search_images(q=, limit=)` | `GET /api/v1/images/search` |
| | `get_image(id=)` | `GET /api/v1/images/{id}` |
| | `delete_image(id=)` | `DELETE /api/v1/images/{id}` |
| | `create_signed_url(id=, expires_in_seconds=3600)` (Pro) | `POST /api/v1/images/{id}/signed-url` |
| | `update_visibility(id=, visibility=)` | `PATCH /api/v1/images/{id}/visibility` |
| | `delete_image_path(username=, filepath=)` | `DELETE /api/v1/images/path/{username}/{filepath}` |
| `presets` (Pro) | `list_presets()` | `GET /api/v1/settings/presets` |
| | `create_preset(request=)` | `POST /api/v1/settings/presets` |
| | `get_preset(id=)` | `GET /api/v1/settings/presets/{id}` |
| | `update_preset(id=, name=, description=, params=)` | `PUT /api/v1/settings/presets/{id}` |
| | `delete_preset(name=)` | `DELETE /api/v1/settings/presets/{name}` |
| `settings` | `get_settings()` | `GET /api/v1/settings` |
| | `update_settings(request=)` | `PUT /api/v1/settings` |
| `usage` | `get_usage()` | `GET /api/v1/usage` |

All methods also accept `retries`, `server_url`, `timeout_ms` and `http_headers`
to override the client defaults for one call. The request and response models are
in `img_src.models`; each has a pydantic class and a `TypedDict` twin, so you can
pass either a model or a plain dict.

Path parameters (`id`, `name`, `username`, `filepath`) are percent-encoded. An
empty, `.` or `..` segment raises `ValueError` before any request is sent.

API key management, passkeys, account deletion and subscription changes need a
signed-in browser session and are not part of the SDK.

## Uploading

`upload_image` sends `multipart/form-data` with these fields:

- `file` (required): `file_name`, `content` (bytes or a binary stream) and an
  optional `content_type`. The API stores the image under `file_name`.
- `target_path`: a folder such as `blog/2024`. The API appends the file name, so
  the example above is stored at `blog/2024/photo.jpg`. Do not put the file name
  in `target_path`.
- `visibility`: `public` (default) or `private`. Private images need the Pro plan
  and are served only through signed URLs from `create_signed_url`.

Uploading content that is already stored fails with status 409. The error carries
the stored image:

```python
from img_src import errors

try:
    client.images.upload_image(request={"file": {"file_name": "a.png", "content": data}})
except errors.ErrorResponse as e:
    if e.data.error.code == "DUPLICATE_IMAGE":
        print("already uploaded as", e.data.existing_image.id)
    else:
        raise
```

## Listing and pagination

`list_images(path="blog")` lists the images directly inside `blog` and the folders
below it (`image_list_response.folders`). Call `next()` on a result to fetch the
following page. It returns `None` after the last page:

```python
from typing import Optional

from img_src.models import SyncListImagesResponse

res: Optional[SyncListImagesResponse] = client.images.list_images(limit=50, path="blog")
while res is not None:
    for image in res.image_list_response.images:
        print(image.id, image.paths)
    res = res.next()
```

`list_images` returns a `SyncListImagesResponse`, whose `next()` returns the next
page or `None`. `list_images_async` returns an `AsyncListImagesResponse`; there you
write `res = await res.next()`. Both are subclasses of `ListImagesResponse`. The
`Optional[...]` annotation lets mypy accept the loop's last `None`.

## Presets

Presets (Pro) are named sets of transformation parameters, used in CDN URLs as
`?p:<name>`. `get_preset` and `update_preset` take the preset ID, while
`delete_preset` takes the preset name.

```python
res = client.presets.create_preset(
    request={"name": "thumbnail", "params": {"w": 200, "h": 200, "fit": "cover"}}
)
client.presets.update_preset(id=res.preset.id, description=None)  # None clears it
client.presets.delete_preset(name="thumbnail")
```

`update_preset` and `update_settings` send only the fields you pass. Passing
`None` for `description`, `default_max_width` or `default_max_height` clears it.

## Error handling

Every non-success response raises a subclass of `errors.ImgsrcError`, which has
`message`, `status_code`, `headers`, `body` and `raw_response`.

| Error | When |
| --- | --- |
| `errors.ErrorResponse` | The API answered with its JSON error body. `e.data.error` has `code`, `message` and `status`. |
| `errors.ImgsrcDefaultError` | Any other non-success response, such as an HTML 502 from a proxy. |
| `errors.ResponseValidationError` | A success response that does not match the model. `e.cause` is the pydantic error. |

Network failures raise httpx exceptions (`httpx.ConnectError`,
`httpx.TimeoutException`).

Some error bodies carry extra fields:

- `VALIDATION_ERROR` (400): `e.data.error.details` lists each invalid field.
- `RATE_LIMIT_EXCEEDED` (429): `e.data.error.retry_after` is the Unix time the
  limit resets.
- `DUPLICATE_IMAGE` (409): `e.data.existing_image`, see [Uploading](#uploading).

Rate limits are 100 requests per minute on the Free plan and 500 on Pro. Every
response carries `X-RateLimit-Limit`, `X-RateLimit-Remaining` and
`X-RateLimit-Reset`; read them from `res.http_meta.response.headers` or
`e.headers`.

## Retries

Requests are not retried by default. With a `RetryConfig`, the SDK retries 500,
502, 503 and 504 responses with exponential backoff, and a 429 after the wait its
`Retry-After` header asks for:

```python
from img_src import BackoffStrategy, Imgsrc, RetryConfig

retry = RetryConfig(
    "backoff",
    BackoffStrategy(initial_interval=500, max_interval=60_000, exponent=1.5, max_elapsed_time=300_000),
    retry_connection_errors=True,
)

client = Imgsrc(bearer_auth="imgsrc_...", retry_config=retry)  # every call
client.images.get_image(id="a1b2c3d4e5f60718", retries=retry)  # one call
```

Intervals are in milliseconds. `max_elapsed_time` bounds the waits of a call: the
last wait is cut to the time left, and a `Retry-After` longer than the time left
ends the retries and raises the 429 at once.

Some failures are never retried:

- A 429 without `Retry-After` is raised at once. The monthly upload limit
  (`LIMIT_EXCEEDED`) answers this way, and sending the request again gets the same
  answer. The signed URL limit (30 per minute, `RATE_LIMITED`) also answers
  without `Retry-After`; wait a minute before you call `create_signed_url` again.
- POST requests (`upload_image`, `create_preset`, `create_signed_url`) are not
  idempotent. They are retried only when the API cannot have acted on them: a 429
  with `Retry-After`, which the API's rate limiter sends before the request runs,
  and, with `retry_connection_errors=True`, a connection that could not be opened
  (`httpx.ConnectError`, `httpx.ConnectTimeout`, `httpx.PoolTimeout`). A 5xx, a
  read timeout or a dropped connection after the request was sent is raised,
  because the image, preset or signed URL may already exist.
- GET, PUT, PATCH and DELETE requests retry 5xx responses, and with
  `retry_connection_errors=True` also `httpx.ConnectError` and every
  `httpx.TimeoutException`.

## Configuration

```python
import logging

import httpx

from img_src import Imgsrc

client = Imgsrc(
    bearer_auth=lambda: load_api_key(),  # a string, or a callable read per request
    server_url="https://api.img-src.io",  # the default
    timeout_ms=30_000,
    client=httpx.Client(headers={"X-App": "my-app"}),  # any httpx.Client
    async_client=httpx.AsyncClient(),
    debug_logger=logging.getLogger("img_src"),  # logs each request and response
)
```

`timeout_ms` applies to every call and can be overridden per call. Without it, a
client you pass in keeps its own timeout (5 seconds for a plain `httpx.Client()`),
and the clients the SDK creates have no timeout.

The SDK closes the httpx clients it creates when you leave its `with` block (or
`async with` for the async client). It never closes clients you pass in. In a
long-running program, create one `Imgsrc` and reuse it.

## Development

See [CONTRIBUTING.md](CONTRIBUTING.md).

## License

MIT
