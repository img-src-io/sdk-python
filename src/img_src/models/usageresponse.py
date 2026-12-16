from __future__ import annotations
from .credits import Credits, CreditsTypedDict
from .currentperiod import CurrentPeriod, CurrentPeriodTypedDict
from .planlimits import PlanLimits, PlanLimitsTypedDict
from img_src.types import BaseModel, Nullable
from typing import Literal, Union
from typing_extensions import TypedDict


PlanStatus = Literal[
    "active",
    "cancelled",
    "expired",
    "none",
]
r"""Plan status values the API returns today. The field accepts any string so a new
status does not break parsing."""


class UsageResponseTypedDict(TypedDict):
    plan: str
    r"""User's plan ID"""
    plan_name: str
    r"""Human-readable plan name"""
    plan_status: Union[PlanStatus, str]
    r"""Current plan status"""
    subscription_ends_at: Nullable[int]
    r"""Unix timestamp when the subscription ends (for cancelled plans)"""
    plan_limits: PlanLimitsTypedDict
    total_images: int
    r"""Number of images currently stored (decreases on delete)"""
    storage_used_bytes: int
    r"""Total storage used in bytes"""
    storage_used_mb: float
    r"""Total storage used in MB"""
    storage_used_gb: float
    r"""Total storage used in GB"""
    current_period: CurrentPeriodTypedDict
    credits: CreditsTypedDict


class UsageResponse(BaseModel):
    plan: str
    r"""User's plan ID"""

    plan_name: str
    r"""Human-readable plan name"""

    plan_status: Union[PlanStatus, str]
    r"""Current plan status"""

    subscription_ends_at: Nullable[int]
    r"""Unix timestamp when the subscription ends (for cancelled plans)"""

    plan_limits: PlanLimits

    total_images: int
    r"""Number of images currently stored (decreases on delete)"""

    storage_used_bytes: int
    r"""Total storage used in bytes"""

    storage_used_mb: float
    r"""Total storage used in MB"""

    storage_used_gb: float
    r"""Total storage used in GB"""

    current_period: CurrentPeriod

    credits: Credits
