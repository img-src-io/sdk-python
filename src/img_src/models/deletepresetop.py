from __future__ import annotations

from typing import Optional

import pydantic
from typing_extensions import Annotated, TypedDict

from img_src.types import BaseModel

from .httpmetadata import HTTPMetadata, HTTPMetadataTypedDict
from .deletepresetresponse import DeletePresetResponse, DeletePresetResponseTypedDict


class DeletePresetResponse1TypedDict(TypedDict):
    http_meta: HTTPMetadataTypedDict
    delete_preset_response: DeletePresetResponseTypedDict
    r"""Preset deleted"""


class DeletePresetResponse1(BaseModel):
    http_meta: Annotated[Optional[HTTPMetadata], pydantic.Field(exclude=True)] = None

    delete_preset_response: DeletePresetResponse
    r"""Preset deleted"""
