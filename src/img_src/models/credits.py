from __future__ import annotations
from img_src.types import BaseModel
from typing_extensions import TypedDict


class CreditsTypedDict(TypedDict):
    storage_bytes: int
    r"""Storage credits in bytes"""
    api_requests: int
    r"""API request credits"""
    transformations: int
    r"""Transformation credits"""


class Credits(BaseModel):
    storage_bytes: int
    r"""Storage credits in bytes"""

    api_requests: int
    r"""API request credits"""

    transformations: int
    r"""Transformation credits"""
