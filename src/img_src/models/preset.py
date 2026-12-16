from __future__ import annotations
from img_src.types import BaseModel, Nullable
from typing import Any, Dict
from typing_extensions import TypedDict


class PresetTypedDict(TypedDict):
    id: str
    r"""Preset ID"""
    name: str
    r"""Preset name"""
    description: Nullable[str]
    r"""Optional description"""
    params: Dict[str, Nullable[Any]]
    r"""Transformation parameters"""
    created_at: int
    r"""Creation timestamp (Unix epoch)"""
    updated_at: int
    r"""Last update timestamp (Unix epoch)"""
    usage_count: int
    r"""Number of times this preset has been used"""


class Preset(BaseModel):
    id: str
    r"""Preset ID"""

    name: str
    r"""Preset name"""

    description: Nullable[str]
    r"""Optional description"""

    params: Dict[str, Nullable[Any]]
    r"""Transformation parameters"""

    created_at: int
    r"""Creation timestamp (Unix epoch)"""

    updated_at: int
    r"""Last update timestamp (Unix epoch)"""

    usage_count: int
    r"""Number of times this preset has been used"""
