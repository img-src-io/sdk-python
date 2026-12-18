"""Pagination as callers write it. ``test_typing.py`` type-checks this file with mypy."""

from typing import Optional

from typing_extensions import assert_type

from img_src import Imgsrc
from img_src.models import (
    AsyncListImagesResponse,
    ImageListResponse,
    ListImagesResponse,
    SyncListImagesResponse,
)


def sync_pages(sdk: Imgsrc) -> None:
    first = sdk.images.list_images(limit=50, path="blog")
    assert_type(first, SyncListImagesResponse)
    assert_type(first.next(), Optional[SyncListImagesResponse])

    res: Optional[SyncListImagesResponse] = first
    while res is not None:
        assert_type(res.image_list_response, ImageListResponse)
        res = res.next()

    following = first.next()
    if following is not None:
        assert_type(following.image_list_response, ImageListResponse)


async def async_pages(sdk: Imgsrc) -> None:
    first = await sdk.images.list_images_async(limit=50, path="blog")
    assert_type(first, AsyncListImagesResponse)
    assert_type(await first.next(), Optional[AsyncListImagesResponse])

    res: Optional[AsyncListImagesResponse] = first
    while res is not None:
        assert_type(res.image_list_response, ImageListResponse)
        res = await res.next()


def either(page: ListImagesResponse) -> ImageListResponse:
    """Code written against the shared base class keeps type-checking."""
    return page.image_list_response
