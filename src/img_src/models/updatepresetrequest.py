from __future__ import annotations
from img_src.types import BaseModel, Nullable, OptionalNullable, UNSET
from typing import Any, Dict, Optional
from typing_extensions import NotRequired, TypedDict


class UpdatePresetRequestTypedDict(TypedDict):
    name: NotRequired[str]
    r"""New preset name (1-50 characters)"""
    description: NotRequired[Nullable[str]]
    r"""New description (max 200 characters, null to clear)"""
    params: NotRequired[Dict[str, Nullable[Any]]]
    r"""New transformation parameters"""


class UpdatePresetRequest(BaseModel):
    name: Optional[str] = None
    r"""New preset name (1-50 characters)"""

    description: OptionalNullable[str] = UNSET
    r"""New description (max 200 characters, null to clear)"""

    params: Optional[Dict[str, Nullable[Any]]] = None
    r"""New transformation parameters"""
