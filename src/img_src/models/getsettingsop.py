from __future__ import annotations

from typing import Optional

import pydantic
from typing_extensions import Annotated, TypedDict

from img_src.types import BaseModel

from .httpmetadata import HTTPMetadata, HTTPMetadataTypedDict
from .settingsresponse import SettingsResponse, SettingsResponseTypedDict


class GetSettingsResponseTypedDict(TypedDict):
    http_meta: HTTPMetadataTypedDict
    settings_response: SettingsResponseTypedDict
    r"""User settings"""


class GetSettingsResponse(BaseModel):
    http_meta: Annotated[Optional[HTTPMetadata], pydantic.Field(exclude=True)] = None

    settings_response: SettingsResponse
    r"""User settings"""
