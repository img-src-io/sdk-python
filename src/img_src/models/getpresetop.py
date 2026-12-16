from __future__ import annotations

from typing import Optional

import pydantic
from typing_extensions import Annotated, TypedDict

from img_src.types import BaseModel

from .httpmetadata import HTTPMetadata, HTTPMetadataTypedDict
from .preset import Preset, PresetTypedDict


class GetPresetResponseTypedDict(TypedDict):
    http_meta: HTTPMetadataTypedDict
    preset: PresetTypedDict
    r"""Preset details"""


class GetPresetResponse(BaseModel):
    http_meta: Annotated[Optional[HTTPMetadata], pydantic.Field(exclude=True)] = None

    preset: Preset
    r"""Preset details"""
