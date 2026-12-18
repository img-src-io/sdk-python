# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What This Is

Official Python SDK for the [img-src.io](https://img-src.io) image CDN API. It was bootstrapped with a code generator and is now maintained by hand: edit the files directly and mirror API changes yourself. When the published OpenAPI spec and the API's behavior disagree, follow the behavior. Report SDK/API mismatches as issues in this repository.

Package name: `img-src` (import as `img_src`). Python >=3.10. Uses `httpx` for HTTP and `pydantic` v2 for models.

## Commands

```bash
uv sync                   # setup (.venv with dev dependencies)
uv run pytest             # run all tests
uv run pytest tests/test_images.py
uv run pytest -k "test_name"
uv run mypy src/          # type check
uv run pyright            # second type checker (src/ only)
uv run pylint src/        # lint; pylintrc sets fail-under=10

uv build                  # build sdist + wheel
uv publish --token $PYPI_TOKEN   # or: ./scripts/publish.sh
```

CI (`.github/workflows/ci.yml`) runs `pytest` on Python 3.10–3.14 and `mypy` + `pylint` on 3.14 for pushes and PRs to `main`. A `v*` tag runs the tests again and publishes to PyPI (`cd.yml`). `pylint` 4.2 needs Python 3.11+, so the dev group installs it only there.

## Architecture

```
src/img_src/
├── sdk.py              # Imgsrc — entry point, lazy-loads the resource classes
├── sdkconfiguration.py # SDKConfiguration dataclass (server, auth, retry, timeout, clients)
├── basesdk.py          # BaseSDK — builds, sends and retries requests; parse() maps responses and errors
├── httpclient.py       # HttpClient/AsyncHttpClient protocols (httpx-compatible)
├── images.py           # Images: upload, list (paginated), search, get, delete, signed URL, visibility, delete by path
├── presets.py          # Presets (Pro): list, create, get, update, delete (by name)
├── settings.py         # Settings: get, update
├── usage.py            # Usage: get
├── models/             # Pydantic models + TypedDict twins (request bodies, responses, *op.py response wrappers)
├── errors/             # ImgsrcError → ErrorResponse, ImgsrcDefaultError, ResponseValidationError
├── types/              # BaseModel config, Nullable, OptionalNullable, UNSET sentinel
├── utils/              # retries (RetryConfig, BackoffStrategy; rules under Key patterns), logger
└── _version.py         # __version__ and the User-Agent string
```

**Key patterns:**
- Each operation is a sync method and an `_async` twin. Both call `BaseSDK._request` / `_request_async` with the method, the path, and `query` / `json` / multipart `files`+`data`, then `parse(res, expected_status, Model)`.
- Path parameters go through `segment()`, which percent-encodes them and raises `ValueError` for empty, `.` and `..` segments (URL parsers on both sides resolve dot segments even when percent-encoded) (`delete_image_path` keeps the slashes in `filepath`).
- `parse()` raises `ErrorResponse` for any non-2xx JSON error body, `ImgsrcDefaultError` for other failures, and `ResponseValidationError` when a success body does not fit the model.
- Request bodies are serialized with `body(Model, value)`. One serializer on `types.BaseModel` drops fields left `UNSET` and `None` on optional fields that default to `None`; a nullable field defaulting to `UNSET` keeps an explicit `None` and sends `null` (that is how `description=None` clears a preset description).
- Response enums (`visibility`, `plan_status`) are typed `Union[Literal[...], str]` so a new server value does not break parsing; request parameters use the closed `Literal`.
- `basesdk` imports `img_src.errors` inside `parse()`/`_error()` so `import img_src` stays light; models load with the first resource.
- Responses are wrapped (`UploadImageResponse.upload_response`, `.http_meta`); `ListImagesResponse.next()` pages with the API's `has_more`. `list_images` returns `SyncListImagesResponse` and `list_images_async` returns `AsyncListImagesResponse` (`models/listimagesop.py`), so `next()` types as a page in sync code and as an awaitable in async code. `tests/test_typing.py` runs mypy over `tests/typecheck/pagination.py` to keep it that way.
- Auth: Bearer token (`bearer_auth`), a string or a callable read on every request. `SDKConfiguration.security` is `field(repr=False)`, because the dataclass repr printed the key; `TestApiKeyStaysOutOfLogs` checks reprs and debug logs.
- Retries cover 500, 502, 503, 504 and a 429 that carries `Retry-After`. A 429 without it (the monthly upload limit, `LIMIT_EXCEEDED`) is raised at once. POST (`upload_image`, `create_preset`, `create_signed_url`) is retried only on a 429 with `Retry-After`, which the API's rate limiter sends before any handler runs, and, with `retry_connection_errors`, on `PRE_SEND_ERRORS` (`ConnectError`, `ConnectTimeout`, `PoolTimeout`). Never on a 5xx or a read timeout: those handlers can answer 500 after they stored the result, and a retry then gets 409. `basesdk` passes `method != "POST"` to `retry()` for this.
- Retries never wait past `max_elapsed_time`: the last backoff wait is cut to the time left, and a `Retry-After` longer than that returns the 429 at once. Without `timeout_ms` the request uses the httpx client's own timeout (`USE_CLIENT_DEFAULT`); the clients the SDK creates are built with `timeout=None`.

## Tests

- Unit tests fake only the httpx transport (`tests/conftest.py`: `Transport`). The `call` fixture runs each test through the sync and the async method; `call.run(page.next())` awaits in async mode.
- `tests/test_client.py` holds the per-operation tables (`OPERATIONS`, `PATH_PARAMETERS`). Add a new operation there and every route, option, error and path-encoding check covers it.
- Retry tests take the `clock` fixture, which swaps the clock, sleeps and jitter of `img_src.utils.retries` only. No unit test sleeps for real.
- `tests/test_e2e.py` needs `IMGSRC_API_KEY` and `IMGSRC_SERVER_URL`. Names and image bytes carry a per-run id, and list/search use `wait_for`, a bounded poll that returns as soon as the image shows up.

## API contract notes

- Upload `target_path` is a folder; the API stores the image at `{target_path}/{file name of the multipart part}`.
- List images filters with the `path` query parameter.
- Signed URLs take only `expires_in_seconds` (60–604800). The SDK always sends them in a JSON body.
- `UsageResponse.plan_status` accepts any string; known values are `active`, `cancelled`, `expired`, `none`.
- The SDK covers what an `imgsrc_` API key may call. Session-only routes (API keys, passkeys, account deletion, subscription changes) and `GET /api/v1/subscription` are intentionally left out.

## Pull Requests

Write PR titles and bodies in English. The body follows `.github/PULL_REQUEST_TEMPLATE.md`: Summary, Problem, Changes, Testing, Compatibility, Not covered, Follow-ups, Checklist. Drop sections that do not apply.
