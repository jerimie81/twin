"""Routing and policy decisions.

A routing decision answers: "Given this input and policy, may the request be
sent to the selected provider, and what redaction (if any) must be applied?"

A policy decision answers: "Given a proposed action, is it allowed under the
current consent, jurisdiction, and degraded state?"

Both are first-class records written to the audit log.
"""

from __future__ import annotations

from enum import Enum
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field

from twin.memory.types import DataClass


class RoutingVerdict(str, Enum):
    ALLOW = "allow"
    REDACT = "redact"
    DENY = "deny"


class DegradedMode(str, Enum):
    NORMAL = "normal"
    CLOUD_UNAVAILABLE = "cloud_unavailable"
    PROVIDER_FAILURE = "provider_failure"
    POLICY_LOCKDOWN = "policy_lockdown"


class RoutingRequest(BaseModel):
    """The input to a routing decision."""
    model_config = ConfigDict(extra="forbid")

    profile: str
    data_class: DataClass
    sensitivity: str = "internal"
    cloud_routing_enabled: bool = False
    provider: str
    degraded_mode: DegradedMode = DegradedMode.NORMAL


class RoutingDecision(BaseModel):
    """The result of evaluating a routing request."""
    model_config = ConfigDict(extra="forbid")

    request: RoutingRequest
    verdict: RoutingVerdict
    redaction_applied: bool = False
    reason: str
    policy_version: str = "0.1.0"


class PolicyVerdict(str, Enum):
    ALLOW = "allow"
    REQUIRE_APPROVAL = "require_approval"
    DENY = "deny"


class ActionRequest(BaseModel):
    """A proposed external or irreversible action for policy evaluation."""
    model_config = ConfigDict(extra="forbid")

    action_kind: str
    profile: str
    recipient: Optional[str] = None
    data_class: DataClass = DataClass.LOCAL_ONLY
    jurisdiction: Optional[str] = None
    consent_id: Optional[str] = None
    connector: Optional[str] = None
    approval_method: str = "interactive"
    degraded_mode: DegradedMode = DegradedMode.NORMAL


class PolicyDecision(BaseModel):
    """The result of evaluating a proposed action."""
    model_config = ConfigDict(extra="forbid")

    request: ActionRequest
    verdict: PolicyVerdict
    reason: str
    idempotency_key: Optional[str] = None
    policy_version: str = "0.1.0"
