from __future__ import annotations

from typing import Optional

import pydantic
from typing_extensions import Annotated, TypedDict

from img_src.types import BaseModel

from .httpmetadata import HTTPMetadata, HTTPMetadataTypedDict
from .searchresponse import SearchResponse, SearchResponseTypedDict


class SearchImagesResponseTypedDict(TypedDict):
    http_meta: HTTPMetadataTypedDict
    search_response: SearchResponseTypedDict
    r"""Search results"""


class SearchImagesResponse(BaseModel):
    http_meta: Annotated[Optional[HTTPMetadata], pydantic.Field(exclude=True)] = None

    search_response: SearchResponse
    r"""Search results"""
