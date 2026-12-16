from __future__ import annotations

from typing import Optional

import pydantic
from typing_extensions import Annotated, TypedDict

from img_src.types import BaseModel

from .httpmetadata import HTTPMetadata, HTTPMetadataTypedDict
from .settingsupdateresponse import SettingsUpdateResponse, SettingsUpdateResponseTypedDict


class UpdateSettingsResponseTypedDict(TypedDict):
    http_meta: HTTPMetadataTypedDict
    settings_update_response: SettingsUpdateResponseTypedDict
    r"""Updated user settings"""


class UpdateSettingsResponse(BaseModel):
    http_meta: Annotated[Optional[HTTPMetadata], pydantic.Field(exclude=True)] = None

    settings_update_response: SettingsUpdateResponse
    r"""Updated user settings"""
