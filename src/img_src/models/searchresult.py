from __future__ import annotations
from .visibility import Visibility
from datetime import datetime
from img_src.types import BaseModel
from typing import List, Optional, Union
from typing_extensions import NotRequired, TypedDict


class SearchResultTypedDict(TypedDict):
    id: str
    r"""Image ID"""
    original_filename: str
    r"""Original filename"""
    paths: List[str]
    r"""All paths for this image"""
    size: int
    r"""File size in bytes"""
    uploaded_at: datetime
    r"""Upload timestamp"""
    url: str
    r"""API endpoint URL"""
    visibility: Union[Visibility, str]
    r"""Image visibility (public or private)"""
    sanitized_filename: NotRequired[str]
    r"""Sanitized filename"""
    cdn_url: NotRequired[str]
    r"""CDN URL"""


class SearchResult(BaseModel):
    id: str
    r"""Image ID"""

    original_filename: str
    r"""Original filename"""

    paths: List[str]
    r"""All paths for this image"""

    size: int
    r"""File size in bytes"""

    uploaded_at: datetime
    r"""Upload timestamp"""

    url: str
    r"""API endpoint URL"""

    visibility: Union[Visibility, str]
    r"""Image visibility (public or private)"""

    sanitized_filename: Optional[str] = None
    r"""Sanitized filename"""

    cdn_url: Optional[str] = None
    r"""CDN URL"""
