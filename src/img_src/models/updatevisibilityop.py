from __future__ import annotations

from typing import Optional

import pydantic
from typing_extensions import Annotated, TypedDict

from img_src.types import BaseModel

from .httpmetadata import HTTPMetadata, HTTPMetadataTypedDict
from .updatevisibilityresponse import UpdateVisibilityResponse, UpdateVisibilityResponseTypedDict


class UpdateVisibilityResponse1TypedDict(TypedDict):
    http_meta: HTTPMetadataTypedDict
    update_visibility_response: UpdateVisibilityResponseTypedDict
    r"""Visibility updated"""


class UpdateVisibilityResponse1(BaseModel):
    http_meta: Annotated[Optional[HTTPMetadata], pydantic.Field(exclude=True)] = None

    update_visibility_response: UpdateVisibilityResponse
    r"""Visibility updated"""
