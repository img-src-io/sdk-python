from __future__ import annotations

from typing import Optional

import pydantic
from typing_extensions import Annotated, TypedDict

from img_src.types import BaseModel

from .httpmetadata import HTTPMetadata, HTTPMetadataTypedDict
from .signedurlresponse import SignedURLResponse, SignedURLResponseTypedDict


class CreateSignedURLResponseTypedDict(TypedDict):
    http_meta: HTTPMetadataTypedDict
    signed_url_response: SignedURLResponseTypedDict
    r"""Signed URL created"""


class CreateSignedURLResponse(BaseModel):
    http_meta: Annotated[Optional[HTTPMetadata], pydantic.Field(exclude=True)] = None

    signed_url_response: SignedURLResponse
    r"""Signed URL created"""
