from __future__ import annotations
from .usersettings import UserSettings, UserSettingsTypedDict
from img_src.types import BaseModel
from typing_extensions import TypedDict


class SettingsResponseTypedDict(TypedDict):
    settings: UserSettingsTypedDict


class SettingsResponse(BaseModel):
    settings: UserSettings
