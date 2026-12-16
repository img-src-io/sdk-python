from __future__ import annotations

from typing import Optional

import pydantic
from typing_extensions import Annotated, TypedDict

from img_src.types import BaseModel

from .httpmetadata import HTTPMetadata, HTTPMetadataTypedDict
from .deleteresponse import DeleteResponse, DeleteResponseTypedDict


class DeleteImageResponseTypedDict(TypedDict):
    http_meta: HTTPMetadataTypedDict
    delete_response: DeleteResponseTypedDict
    r"""Image deleted"""


class DeleteImageResponse(BaseModel):
    http_meta: Annotated[Optional[HTTPMetadata], pydantic.Field(exclude=True)] = None

    delete_response: DeleteResponse
    r"""Image deleted"""
