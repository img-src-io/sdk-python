from __future__ import annotations

from typing import Optional

import pydantic
from typing_extensions import Annotated, TypedDict

from img_src.types import BaseModel

from .httpmetadata import HTTPMetadata, HTTPMetadataTypedDict
from .listpresetsresponse import ListPresetsResponse, ListPresetsResponseTypedDict


class ListPresetsResponse1TypedDict(TypedDict):
    http_meta: HTTPMetadataTypedDict
    list_presets_response: ListPresetsResponseTypedDict
    r"""List of presets"""


class ListPresetsResponse1(BaseModel):
    http_meta: Annotated[Optional[HTTPMetadata], pydantic.Field(exclude=True)] = None

    list_presets_response: ListPresetsResponse
    r"""List of presets"""
