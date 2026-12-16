from __future__ import annotations
from img_src.types import BaseModel
from typing import Any, Dict, List, Optional
from typing_extensions import NotRequired, TypedDict


class ErrorDetailTypedDict(TypedDict):
    code: str
    r"""Error code (e.g., NOT_FOUND, UNAUTHORIZED, VALIDATION_ERROR)"""
    message: str
    r"""Human-readable error message"""
    status: int
    r"""HTTP status code"""
    path: NotRequired[str]
    r"""Request path (optional)"""
    retry_after: NotRequired[int]
    r"""Unix timestamp when the rate limit resets (429 RATE_LIMIT_EXCEEDED only)"""
    details: NotRequired[List[Dict[str, Any]]]
    r"""One entry per invalid field, with ``path``, ``message`` and ``code`` (400 VALIDATION_ERROR only)"""


class ErrorDetail(BaseModel):
    code: str
    r"""Error code (e.g., NOT_FOUND, UNAUTHORIZED, VALIDATION_ERROR)"""

    message: str
    r"""Human-readable error message"""

    status: int
    r"""HTTP status code"""

    path: Optional[str] = None
    r"""Request path (optional)"""

    retry_after: Optional[int] = None
    r"""Unix timestamp when the rate limit resets (429 RATE_LIMIT_EXCEEDED only)"""

    details: Optional[List[Dict[str, Any]]] = None
    r"""One entry per invalid field, with ``path``, ``message`` and ``code`` (400 VALIDATION_ERROR only)"""
