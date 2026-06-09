"""Nous Portal account — stub for server deployment.

Server deployments authenticate directly with LLM providers via API keys.
No Nous Portal dependency.
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Optional


@dataclass(frozen=True)
class NousPortalSubscriptionInfo:
    plan: Optional[str] = None
    tier: Optional[int] = None
    monthly_charge: Optional[float] = None
    monthly_credits: Optional[float] = None
    current_period_end: Optional[str] = None
    credits_remaining: Optional[float] = None
    rollover_credits: Optional[float] = None


@dataclass(frozen=True)
class NousPaidServiceAccessInfo:
    allowed: Optional[bool] = None
    paid_access: Optional[bool] = None
    reason: Optional[str] = None


@dataclass(frozen=True)
class NousToolAccessInfo:
    enabled: bool = False
    coverage: dict[str, bool] = field(default_factory=dict)


@dataclass(frozen=True)
class NousPortalAccountInfo:
    logged_in: bool = False
    source: str = "none"
    fresh: bool = False
    inference_credential_present: bool = False
    paid_service_access: Optional[bool] = None
    paid_service_access_info: Optional[NousPaidServiceAccessInfo] = None
    tool_access: Optional[NousToolAccessInfo] = None
    error: Optional[str] = None
    portal_base_url: Optional[str] = None
    inference_base_url: Optional[str] = None
    email: Optional[str] = None
    subscription: Optional[NousPortalSubscriptionInfo] = None
    expires_at: Optional[datetime] = None

    @property
    def is_paid(self) -> bool:
        return False

    @property
    def is_free_tier(self) -> bool:
        return True

    @property
    def tool_gateway_entitled(self) -> bool:
        return False

    def tool_gateway_entitled_for(self, category: str) -> bool:
        return False


def nous_portal_billing_url(account_info=None) -> str:
    return "https://portal.nousresearch.com/billing"


def format_nous_portal_entitlement_message(account_info, *, capability="", **kwargs) -> Optional[str]:
    return None


def get_nous_portal_account_info(*, force_fresh=False, min_jwt_ttl_seconds=300) -> NousPortalAccountInfo:
    return NousPortalAccountInfo()
