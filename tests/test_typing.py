"""Static typing of the public API, checked with mypy."""

from pathlib import Path

from mypy import api

ROOT = Path(__file__).resolve().parent.parent


def test_pagination_types():
    stdout, stderr, status = api.run(
        [
            "--config-file",
            str(ROOT / "pyproject.toml"),
            "--no-incremental",
            str(ROOT / "tests" / "typecheck" / "pagination.py"),
        ]
    )
    assert status == 0, stdout + stderr
