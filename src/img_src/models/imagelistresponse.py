from __future__ import annotations
from .folderitem import FolderItem, FolderItemTypedDict
from .imagelistitem import ImageListItem, ImageListItemTypedDict
from img_src.types import BaseModel
from typing import List, Optional
from typing_extensions import NotRequired, TypedDict


class ImageListResponseTypedDict(TypedDict):
    images: List[ImageListItemTypedDict]
    folders: List[FolderItemTypedDict]
    total: int
    r"""Total count of images (in current path)"""
    limit: int
    r"""Maximum items per page"""
    offset: int
    r"""Current offset"""
    has_more: bool
    r"""Whether more items exist"""
    path_filter: NotRequired[str]
    r"""Current path filter (if any)"""


class ImageListResponse(BaseModel):
    images: List[ImageListItem]

    folders: List[FolderItem]

    total: int
    r"""Total count of images (in current path)"""

    limit: int
    r"""Maximum items per page"""

    offset: int
    r"""Current offset"""

    has_more: bool
    r"""Whether more items exist"""

    path_filter: Optional[str] = None
    r"""Current path filter (if any)"""
