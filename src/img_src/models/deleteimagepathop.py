from __future__ import annotations

from typing import Optional

import pydantic
from typing_extensions import Annotated, TypedDict

from img_src.types import BaseModel

from .httpmetadata import HTTPMetadata, HTTPMetadataTypedDict
from .pathdeleteresponse import PathDeleteResponse, PathDeleteResponseTypedDict


class DeleteImagePathResponseTypedDict(TypedDict):
    http_meta: HTTPMetadataTypedDict
    path_delete_response: PathDeleteResponseTypedDict
    r"""Path deleted"""


class DeleteImagePathResponse(BaseModel):
    http_meta: Annotated[Optional[HTTPMetadata], pydantic.Field(exclude=True)] = None

    path_delete_response: PathDeleteResponse
    r"""Path deleted"""
