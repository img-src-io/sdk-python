from __future__ import annotations
from img_src.types import BaseModel, Nullable
from typing import Any, Dict, Optional
from typing_extensions import NotRequired, TypedDict


class CreatePresetRequestTypedDict(TypedDict):
    name: str
    r"""Preset name (1-50 characters)"""
    params: Dict[str, Nullable[Any]]
    r"""Transformation parameters"""
    description: NotRequired[str]
    r"""Optional description (max 200 characters)"""


class CreatePresetRequest(BaseModel):
    name: str
    r"""Preset name (1-50 characters)"""

    params: Dict[str, Nullable[Any]]
    r"""Transformation parameters"""

    description: Optional[str] = None
    r"""Optional description (max 200 characters)"""
