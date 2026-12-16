from __future__ import annotations
from img_src.types import BaseModel
from typing import List, Optional
from typing_extensions import NotRequired, TypedDict


class UserSettingsTypedDict(TypedDict):
    id: str
    r"""Clerk user ID"""
    username: str
    r"""Username"""
    plan: str
    r"""Plan ID, e.g. ``free`` or ``pro``"""
    delivery_formats: List[str]
    r"""Preferred delivery formats (ordered)"""
    default_quality: int
    r"""Default image quality (1-100)"""
    default_fit_mode: str
    r"""Default fit mode"""
    theme: str
    r"""UI theme"""
    language: str
    r"""UI language"""
    created_at: int
    r"""Account creation timestamp (Unix epoch)"""
    updated_at: int
    r"""Last update timestamp (Unix epoch)"""
    total_uploads: int
    r"""Number of images currently stored (decreases on delete)"""
    storage_used_bytes: int
    r"""Total storage used in bytes"""
    email: NotRequired[str]
    r"""Email address"""
    default_max_width: NotRequired[int]
    r"""Default maximum width"""
    default_max_height: NotRequired[int]
    r"""Default maximum height"""


class UserSettings(BaseModel):
    id: str
    r"""Clerk user ID"""

    username: str
    r"""Username"""

    plan: str
    r"""Plan ID, e.g. ``free`` or ``pro``"""

    delivery_formats: List[str]
    r"""Preferred delivery formats (ordered)"""

    default_quality: int
    r"""Default image quality (1-100)"""

    default_fit_mode: str
    r"""Default fit mode"""

    theme: str
    r"""UI theme"""

    language: str
    r"""UI language"""

    created_at: int
    r"""Account creation timestamp (Unix epoch)"""

    updated_at: int
    r"""Last update timestamp (Unix epoch)"""

    total_uploads: int
    r"""Number of images currently stored (decreases on delete)"""

    storage_used_bytes: int
    r"""Total storage used in bytes"""

    email: Optional[str] = None
    r"""Email address"""

    default_max_width: Optional[int] = None
    r"""Default maximum width"""

    default_max_height: Optional[int] = None
    r"""Default maximum height"""
