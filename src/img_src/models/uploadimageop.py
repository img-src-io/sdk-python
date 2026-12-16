from __future__ import annotations

import io
from typing import IO, Optional, Union

import pydantic
from typing_extensions import Annotated, NotRequired, TypedDict

from img_src.types import BaseModel

from .httpmetadata import HTTPMetadata, HTTPMetadataTypedDict
from .uploadresponse import UploadResponse, UploadResponseTypedDict
from .visibility import Visibility


class FileTypedDict(TypedDict):
    file_name: str
    r"""File name sent in the multipart part. The API stores the image under this name."""
    content: Union[bytes, IO[bytes], io.IOBase]
    r"""File content as bytes or a binary stream"""
    content_type: NotRequired[str]
    r"""MIME type of the part; guessed from ``file_name`` when omitted"""


class File(BaseModel):
    file_name: str
    r"""File name sent in the multipart part. The API stores the image under this name."""

    content: Union[bytes, IO[bytes], io.IOBase]
    r"""File content as bytes or a binary stream"""

    content_type: Optional[str] = None
    r"""MIME type of the part; guessed from ``file_name`` when omitted"""


class UploadImageRequestBodyTypedDict(TypedDict):
    file: FileTypedDict
    r"""Image file to upload"""
    target_path: NotRequired[str]
    r"""Folder to upload into, e.g. ``blog/2024``. The API appends the file name."""
    visibility: NotRequired[Visibility]
    r"""``public`` (default) or ``private`` (Pro only)"""


class UploadImageRequestBody(BaseModel):
    file: File
    r"""Image file to upload"""

    target_path: Optional[str] = None
    r"""Folder to upload into, e.g. ``blog/2024``. The API appends the file name."""

    visibility: Optional[Visibility] = None
    r"""``public`` (default) or ``private`` (Pro only)"""


class UploadImageResponseTypedDict(TypedDict):
    http_meta: HTTPMetadataTypedDict
    upload_response: UploadResponseTypedDict
    r"""Image uploaded successfully"""


class UploadImageResponse(BaseModel):
    http_meta: Annotated[Optional[HTTPMetadata], pydantic.Field(exclude=True)] = None

    upload_response: UploadResponse
    r"""Image uploaded successfully"""
