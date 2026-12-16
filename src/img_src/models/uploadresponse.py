from __future__ import annotations
from .visibility import Visibility
from .availableformats import AvailableFormats, AvailableFormatsTypedDict
from .hateoaslinks import HateoasLinks, HateoasLinksTypedDict
from .imagedimensions import ImageDimensions, ImageDimensionsTypedDict
from datetime import datetime
from img_src.types import BaseModel
import pydantic
from typing import List, Optional, Union
from typing_extensions import Annotated, NotRequired, TypedDict


class UploadResponseTypedDict(TypedDict):
    id: str
    r"""Image ID (first 16 characters of SHA256 hash)"""
    hash: str
    r"""Full SHA256 hash of the image content"""
    url: str
    r"""Image path on the CDN, "/{username}/{filepath}"; prefix it with the CDN host"""
    paths: List[str]
    r"""All paths where this image is accessible"""
    size: int
    r"""File size in bytes"""
    format_: str
    r"""Detected image format"""
    available_formats: AvailableFormatsTypedDict
    uploaded_at: datetime
    r"""Upload timestamp"""
    visibility: Union[Visibility, str]
    r"""Image visibility (public or private)"""
    links: HateoasLinksTypedDict
    is_new: NotRequired[bool]
    r"""Whether this is a newly uploaded image (false if duplicate)"""
    dimensions: NotRequired[ImageDimensionsTypedDict]


class UploadResponse(BaseModel):
    id: str
    r"""Image ID (first 16 characters of SHA256 hash)"""

    hash: str
    r"""Full SHA256 hash of the image content"""

    url: str
    r"""Image path on the CDN, "/{username}/{filepath}"; prefix it with the CDN host"""

    paths: List[str]
    r"""All paths where this image is accessible"""

    size: int
    r"""File size in bytes"""

    format_: Annotated[str, pydantic.Field(alias="format")]
    r"""Detected image format"""

    available_formats: AvailableFormats

    uploaded_at: datetime
    r"""Upload timestamp"""

    visibility: Union[Visibility, str]
    r"""Image visibility (public or private)"""

    links: Annotated[HateoasLinks, pydantic.Field(alias="_links")]

    is_new: Optional[bool] = None
    r"""Whether this is a newly uploaded image (false if duplicate)"""

    dimensions: Optional[ImageDimensions] = None
