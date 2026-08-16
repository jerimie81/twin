"""Routing engine for Project Twin."""

from __future__ import annotations

from typing import Optional

from ..config.settings import Settings
from ..memory.types import DataClass
from .redaction import redact_sensitive_text
from .types import DegradedMode, RoutingDecision, RoutingRequest, RoutingVerdict


def evaluate_routing(
    request: RoutingRequest,
    settings: Optional[Settings] = None,
) -> RoutingDecision:
    """Evaluate whether an inference request is permitted to reach the target provider."""
    if request.degraded_mode == DegradedMode.POLICY_LOCKDOWN:
        return RoutingDecision(
            request=request,
            verdict=RoutingVerdict.DENY,
            redaction_applied=False,
            reason="Policy lockdown mode: all inference routing is suspended.",
        )

    is_cloud_dest = request.provider.lower() in ("cloud", "hybrid")

    if is_cloud_dest:
        settings_cloud_ok = settings.provider.cloud_routing_enabled if settings else True
        if not (request.cloud_routing_enabled and settings_cloud_ok):
            return RoutingDecision(
                request=request,
                verdict=RoutingVerdict.DENY,
                redaction_applied=False,
                reason="Cloud routing is not authorized by user policy.",
            )

        if request.data_class == DataClass.LOCAL_ONLY:
            return RoutingDecision(
                request=request,
                verdict=RoutingVerdict.DENY,
                redaction_applied=False,
                reason="LOCAL_ONLY data class must never be sent to a cloud provider.",
            )

        if request.data_class == DataClass.REDACTABLE:
            return RoutingDecision(
                request=request,
                verdict=RoutingVerdict.REDACT,
                redaction_applied=True,
                reason="Data classified as REDACTABLE; redaction required before cloud routing.",
            )

        if request.data_class == DataClass.CLOUD_ALLOWED:
            return RoutingDecision(
                request=request,
                verdict=RoutingVerdict.ALLOW,
                redaction_applied=False,
                reason="Cloud routing authorized and data classified as CLOUD_ALLOWED.",
            )

    return RoutingDecision(
        request=request,
        verdict=RoutingVerdict.ALLOW,
        redaction_applied=False,
        reason=f"Local execution permitted on {request.provider} provider.",
    )
