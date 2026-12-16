from __future__ import annotations

from typing import Optional

import pydantic
from typing_extensions import Annotated, TypedDict

from img_src.types import BaseModel

from .httpmetadata import HTTPMetadata, HTTPMetadataTypedDict
from .preset import Preset, PresetTypedDict


class UpdatePresetResponseTypedDict(TypedDict):
    http_meta: HTTPMetadataTypedDict
    preset: PresetTypedDict
    r"""Preset updated"""


class UpdatePresetResponse(BaseModel):
    http_meta: Annotated[Optional[HTTPMetadata], pydantic.Field(exclude=True)] = None

    preset: Preset
    r"""Preset updated"""
