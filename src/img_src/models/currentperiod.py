from __future__ import annotations
from img_src.types import BaseModel
from typing_extensions import TypedDict


class CurrentPeriodTypedDict(TypedDict):
    period: str
    r"""Period identifier (YYYY-MM format)"""
    period_start: int
    r"""Unix timestamp of period start"""
    period_end: int
    r"""Unix timestamp of period end"""
    uploads: int
    r"""Uploads this period"""
    bandwidth_bytes: int
    r"""Not tracked yet: always 0"""
    api_requests: int
    r"""API requests this period"""
    transformations: int
    r"""Image transformations this period"""


class CurrentPeriod(BaseModel):
    period: str
    r"""Period identifier (YYYY-MM format)"""

    period_start: int
    r"""Unix timestamp of period start"""

    period_end: int
    r"""Unix timestamp of period end"""

    uploads: int
    r"""Uploads this period"""

    bandwidth_bytes: int
    r"""Not tracked yet: always 0"""

    api_requests: int
    r"""API requests this period"""

    transformations: int
    r"""Image transformations this period"""
