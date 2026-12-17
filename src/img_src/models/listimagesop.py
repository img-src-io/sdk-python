from __future__ import annotations

from typing import Awaitable, Callable, Generic, Optional, TypeVar

import pydantic
from typing_extensions import Annotated, TypedDict

from img_src.types import BaseModel

from .httpmetadata import HTTPMetadata, HTTPMetadataTypedDict
from .imagelistresponse import ImageListResponse, ImageListResponseTypedDict

NextT = TypeVar("NextT")


class ListImagesResponseTypedDict(TypedDict):
    http_meta: HTTPMetadataTypedDict
    image_list_response: ImageListResponseTypedDict
    r"""List of images"""


class ListImagesResponse(BaseModel, Generic[NextT]):
    r"""One page of images.

    ``list_images`` returns a :class:`SyncListImagesResponse` and
    ``list_images_async`` an :class:`AsyncListImagesResponse`; both are
    subclasses of this class.
    """

    next: Callable[[], NextT]
    r"""Fetch the next page; returns (or resolves to) ``None`` after the last page."""

    http_meta: Annotated[Optional[HTTPMetadata], pydantic.Field(exclude=True)] = None

    image_list_response: ImageListResponse
    r"""List of images"""


class SyncListImagesResponse(ListImagesResponse[Optional["SyncListImagesResponse"]]):
    r"""A page from ``list_images``: ``res.next()`` returns the next page or ``None``."""


class AsyncListImagesResponse(
    ListImagesResponse[Awaitable[Optional["AsyncListImagesResponse"]]]
):
    r"""A page from ``list_images_async``: ``await res.next()`` returns the next page or ``None``."""
