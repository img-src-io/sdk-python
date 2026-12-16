from __future__ import annotations
from typing import Union
from .visibility import Visibility
from .cdnurls import CdnUrls, CdnUrlsTypedDict
from .hateoaslinks import HateoasLinks, HateoasLinksTypedDict
from .imagemetadata import ImageMetadata, ImageMetadataTypedDict
from img_src.types import BaseModel
import pydantic
from typing_extensions import Annotated, TypedDict


class MetadataResponseTypedDict(TypedDict):
    id: str
    r"""Image ID"""
    metadata: ImageMetadataTypedDict
    urls: CdnUrlsTypedDict
    visibility: Union[Visibility, str]
    r"""Image visibility (public or private)"""
    links: HateoasLinksTypedDict


class MetadataResponse(BaseModel):
    id: str
    r"""Image ID"""

    metadata: ImageMetadata

    urls: CdnUrls

    visibility: Union[Visibility, str]
    r"""Image visibility (public or private)"""

    links: Annotated[HateoasLinks, pydantic.Field(alias="_links")]
