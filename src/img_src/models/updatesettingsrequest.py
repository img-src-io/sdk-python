from __future__ import annotations
from img_src.types import BaseModel, Nullable, OptionalNullable, UNSET
from typing import List, Optional
from typing_extensions import NotRequired, TypedDict


class UpdateSettingsRequestTypedDict(TypedDict):
    delivery_formats: NotRequired[List[str]]
    r"""Preferred delivery formats (ordered)"""
    default_quality: NotRequired[int]
    r"""Default image quality (1-100)"""
    default_fit_mode: NotRequired[str]
    r"""Default fit mode"""
    default_max_width: NotRequired[Nullable[int]]
    r"""Default maximum width (null to clear)"""
    default_max_height: NotRequired[Nullable[int]]
    r"""Default maximum height (null to clear)"""
    theme: NotRequired[str]
    r"""UI theme"""
    language: NotRequired[str]
    r"""UI language"""


class UpdateSettingsRequest(BaseModel):
    delivery_formats: Optional[List[str]] = None
    r"""Preferred delivery formats (ordered)"""

    default_quality: Optional[int] = None
    r"""Default image quality (1-100)"""

    default_fit_mode: Optional[str] = None
    r"""Default fit mode"""

    default_max_width: OptionalNullable[int] = UNSET
    r"""Default maximum width (null to clear)"""

    default_max_height: OptionalNullable[int] = UNSET
    r"""Default maximum height (null to clear)"""

    theme: Optional[str] = None
    r"""UI theme"""

    language: Optional[str] = None
    r"""UI language"""
