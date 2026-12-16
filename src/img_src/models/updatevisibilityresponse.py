from __future__ import annotations
from typing import Union
from img_src.types import BaseModel
from typing_extensions import TypedDict

from .visibility import Visibility


class UpdateVisibilityResponseTypedDict(TypedDict):
    id: str
    r"""Image ID"""
    visibility: Union[Visibility, str]
    r"""New visibility setting"""
    message: str
    r"""Human-readable message"""


class UpdateVisibilityResponse(BaseModel):
    id: str
    r"""Image ID"""

    visibility: Union[Visibility, str]
    r"""New visibility setting"""

    message: str
    r"""Human-readable message"""
