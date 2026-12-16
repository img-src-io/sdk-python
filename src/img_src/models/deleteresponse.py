from __future__ import annotations
from datetime import datetime
from img_src.types import BaseModel
from typing import List, Optional
from typing_extensions import NotRequired, TypedDict


class DeleteResponseTypedDict(TypedDict):
    success: bool
    r"""Operation success flag"""
    message: str
    r"""Human-readable message"""
    deleted_at: datetime
    r"""Deletion timestamp"""
    deleted_paths: NotRequired[List[str]]
    r"""List of deleted paths"""


class DeleteResponse(BaseModel):
    success: bool
    r"""Operation success flag"""

    message: str
    r"""Human-readable message"""

    deleted_at: datetime
    r"""Deletion timestamp"""

    deleted_paths: Optional[List[str]] = None
    r"""List of deleted paths"""
