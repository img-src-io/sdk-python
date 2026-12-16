from __future__ import annotations

from typing import Awaitable, Callable, Optional, Union

import pydantic
from typing_extensions import Annotated, TypedDict

from img_src.types import BaseModel

from .httpmetadata import HTTPMetadata, HTTPMetadataTypedDict
from .imagelistresponse import ImageListResponse, ImageListResponseTypedDict


class ListImagesResponseTypedDict(TypedDict):
    http_meta: HTTPMetadataTypedDict
    image_list_response: ImageListResponseTypedDict
    r"""List of images"""


class ListImagesResponse(BaseModel):
    next: Union[
        Callable[[], Optional[ListImagesResponse]],
        Callable[[], Awaitable[Optional[ListImagesResponse]]],
    ]
    r"""Fetch the next page; returns (or resolves to) ``None`` after the last page."""

    http_meta: Annotated[Optional[HTTPMetadata], pydantic.Field(exclude=True)] = None

    image_list_response: ImageListResponse
    r"""List of images"""
