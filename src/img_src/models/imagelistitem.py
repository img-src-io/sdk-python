from __future__ import annotations
from .visibility import Visibility
from .activesignedurl import ActiveSignedUrl, ActiveSignedUrlTypedDict
from datetime import datetime
from img_src.types import BaseModel
from typing import List, Optional, Union
from typing_extensions import NotRequired, TypedDict


class ImageListItemTypedDict(TypedDict):
    id: str
    r"""Image ID"""
    original_filename: str
    r"""Original filename as uploaded"""
    size: int
    r"""File size in bytes"""
    uploaded_at: datetime
    r"""Upload timestamp"""
    url: str
    r"""API endpoint URL"""
    paths: List[str]
    r"""All paths for this image"""
    visibility: Union[Visibility, str]
    r"""Image visibility (public or private)"""
    sanitized_filename: NotRequired[str]
    r"""Sanitized filename (URL-safe)"""
    cdn_url: NotRequired[str]
    r"""CDN URL for direct access"""
    active_signed_url: NotRequired[ActiveSignedUrlTypedDict]
    r"""Active signed URL (if private and signed URL exists)"""


class ImageListItem(BaseModel):
    id: str
    r"""Image ID"""

    original_filename: str
    r"""Original filename as uploaded"""

    size: int
    r"""File size in bytes"""

    uploaded_at: datetime
    r"""Upload timestamp"""

    url: str
    r"""API endpoint URL"""

    paths: List[str]
    r"""All paths for this image"""

    visibility: Union[Visibility, str]
    r"""Image visibility (public or private)"""

    sanitized_filename: Optional[str] = None
    r"""Sanitized filename (URL-safe)"""

    cdn_url: Optional[str] = None
    r"""CDN URL for direct access"""

    active_signed_url: Optional[ActiveSignedUrl] = None
    r"""Active signed URL (if private and signed URL exists)"""
