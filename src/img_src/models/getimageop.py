from __future__ import annotations

from typing import Optional

import pydantic
from typing_extensions import Annotated, TypedDict

from img_src.types import BaseModel

from .httpmetadata import HTTPMetadata, HTTPMetadataTypedDict
from .metadataresponse import MetadataResponse, MetadataResponseTypedDict


class GetImageResponseTypedDict(TypedDict):
    http_meta: HTTPMetadataTypedDict
    metadata_response: MetadataResponseTypedDict
    r"""Image metadata"""


class GetImageResponse(BaseModel):
    http_meta: Annotated[Optional[HTTPMetadata], pydantic.Field(exclude=True)] = None

    metadata_response: MetadataResponse
    r"""Image metadata"""
