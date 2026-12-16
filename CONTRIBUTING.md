# Contributing to the img-src Python SDK

Thank you for your interest in contributing!

## How to Contribute

### Bug Reports

Open an issue with:

- A clear and descriptive title
- Steps to reproduce the issue
- Expected and actual behavior
- SDK version, Python version, and OS
- Relevant code snippets or error messages

### Feature Requests

Open an issue describing:

- The use case and problem you're trying to solve
- Your proposed solution (if any)

### API Changes

The SDK follows the public img-src API. If you need an endpoint or parameter the
API does not offer, or the SDK disagrees with the API's behavior, open an issue in
this repository: <https://github.com/img-src-io/sdk-python/issues>.

### Documentation

PRs for README and documentation improvements are welcome.

## Development

The SDK is maintained by hand. It uses [uv](https://docs.astral.sh/uv/) and
supports Python 3.10 and later.

```bash
uv sync              # create .venv with the dev dependencies

uv run pytest        # unit tests; live E2E tests skip without credentials
uv run mypy src/     # type check
uv run pylint src/   # lint (must score 10/10)
uv run pyright       # optional second type checker
```

Unit tests fake only the HTTP transport (`httpx.MockTransport`) and assert the
exact request the SDK sends. The live E2E tests in `tests/test_e2e.py` run only
when `IMGSRC_API_KEY` and `IMGSRC_SERVER_URL` are set; they create and delete real
images.

## Code of Conduct

Please read our [Code of Conduct](CODE_OF_CONDUCT.md) before contributing.

## Questions?

Feel free to open an issue or reach out at <support@img-src.io>.
