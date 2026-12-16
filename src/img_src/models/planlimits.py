from __future__ import annotations
from img_src.types import BaseModel, Nullable
from typing_extensions import TypedDict


class PlanLimitsTypedDict(TypedDict):
    max_uploads_per_month: Nullable[int]
    r"""Maximum uploads per month (null = unlimited)"""
    max_storage_bytes: Nullable[int]
    r"""Maximum storage in bytes (null = unlimited)"""
    max_bandwidth_per_month: Nullable[int]
    r"""Maximum bandwidth per month in bytes (null = unlimited)"""
    max_api_requests_per_month: Nullable[int]
    r"""Maximum API requests per month (null = unlimited)"""
    max_transformations_per_month: Nullable[int]
    r"""Maximum image transformations per month (null = unlimited)"""


class PlanLimits(BaseModel):
    max_uploads_per_month: Nullable[int]
    r"""Maximum uploads per month (null = unlimited)"""

    max_storage_bytes: Nullable[int]
    r"""Maximum storage in bytes (null = unlimited)"""

    max_bandwidth_per_month: Nullable[int]
    r"""Maximum bandwidth per month in bytes (null = unlimited)"""

    max_api_requests_per_month: Nullable[int]
    r"""Maximum API requests per month (null = unlimited)"""

    max_transformations_per_month: Nullable[int]
    r"""Maximum image transformations per month (null = unlimited)"""
