from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional

import httpx

from img_src.errors import ImgsrcError
from img_src.models.errordetail import ErrorDetail
from img_src.models.uploadresponse import UploadResponse
from img_src.types import BaseModel


class ErrorResponseData(BaseModel):
    error: ErrorDetail

    existing_image: Optional[UploadResponse] = None
    r"""The image that already has this content (upload 409 DUPLICATE_IMAGE only)"""


@dataclass(unsafe_hash=True)
class ErrorResponse(ImgsrcError):
    """An error the API described with its JSON error body."""

    data: ErrorResponseData = field(hash=False)

    def __init__(
        self,
        data: ErrorResponseData,
        raw_response: httpx.Response,
        body: Optional[str] = None,
    ):
        super().__init__(data.error.message or body or raw_response.text, raw_response, body)
        object.__setattr__(self, "data", data)
