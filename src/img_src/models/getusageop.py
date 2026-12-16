from __future__ import annotations

from typing import Optional

import pydantic
from typing_extensions import Annotated, TypedDict

from img_src.types import BaseModel

from .httpmetadata import HTTPMetadata, HTTPMetadataTypedDict
from .usageresponse import UsageResponse, UsageResponseTypedDict


class GetUsageResponseTypedDict(TypedDict):
    http_meta: HTTPMetadataTypedDict
    usage_response: UsageResponseTypedDict
    r"""Usage statistics"""


class GetUsageResponse(BaseModel):
    http_meta: Annotated[Optional[HTTPMetadata], pydantic.Field(exclude=True)] = None

    usage_response: UsageResponse
    r"""Usage statistics"""
