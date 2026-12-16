from __future__ import annotations
from img_src.types import BaseModel
from typing_extensions import TypedDict


class CdnUrlsTypedDict(TypedDict):
    original: str
    r"""Original format URL"""
    webp: str
    r"""WebP format URL"""
    avif: str
    r"""AVIF format URL"""
    jpeg: str
    r"""JPEG format URL"""
    png: str
    r"""PNG format URL"""
    jxl: str
    r"""JPEG XL format URL"""


class CdnUrls(BaseModel):
    original: str
    r"""Original format URL"""

    webp: str
    r"""WebP format URL"""

    avif: str
    r"""AVIF format URL"""

    jpeg: str
    r"""JPEG format URL"""

    png: str
    r"""PNG format URL"""

    jxl: str
    r"""JPEG XL format URL"""
