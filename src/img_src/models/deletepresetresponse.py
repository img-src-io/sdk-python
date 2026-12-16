from __future__ import annotations
from img_src.types import BaseModel
from typing_extensions import TypedDict


class DeletePresetResponseTypedDict(TypedDict):
    success: bool
    r"""Operation success flag"""
    message: str
    r"""Human-readable message"""


class DeletePresetResponse(BaseModel):
    success: bool
    r"""Operation success flag"""

    message: str
    r"""Human-readable message"""
