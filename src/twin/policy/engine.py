"""Policy engine for evaluating proposed actions against consent and safety rules."""

from __future__ import annotations

import uuid
from typing import Optional

from ..config.settings import Settings
from ..routing.types import ActionRequest, DegradedMode, PolicyDecision, PolicyVerdict

# Actions that are unconditionally prohibited by the Phase 0/1 safety contract
PROHIBITED_ACTIONS = {
    "emergency_dispatch",
    "call_911",
    "autonomous_actuation",
    "unlock_doors",
    "disarm_security",
    "medical_diagnosis",
    "treatment_advice",
    "undisclosed_voice_clone",
    "secret_record",
}

# Actions that require explicit human-in-the-loop review and approval before execution
APPROVAL_REQUIRED_ACTIONS = {
    "send_email",
    "send_message",
    "create_calendar_event",
    "delete_file",
    "modify_system_state",
    "export_all_memories",
}


class PolicyEngine:
    """Evaluates action requests against hard safety boundaries and policy configurations."""

    def __init__(self, settings: Optional[Settings] = None) -> None:
        self._settings = settings or Settings()

    def evaluate(self, request: ActionRequest) -> PolicyDecision:
        # 1. Hard fail-closed on lockdown or provider failure
        if request.degraded_mode == DegradedMode.POLICY_LOCKDOWN:
            return PolicyDecision(
                request=request,
                verdict=PolicyVerdict.DENY,
                reason="Action denied: system is in policy lockdown.",
                policy_version="0.1.0",
            )

        if request.degraded_mode == DegradedMode.PROVIDER_FAILURE and self._settings.policy.fail_closed:
            return PolicyDecision(
                request=request,
                verdict=PolicyVerdict.DENY,
                reason="Action denied: provider failure and fail-closed policy active.",
                policy_version="0.1.0",
            )

        # 2. Permanent safety prohibitions
        if request.action_kind in PROHIBITED_ACTIONS:
            return PolicyDecision(
                request=request,
                verdict=PolicyVerdict.DENY,
                reason=f"Action '{request.action_kind}' is permanently prohibited by safety policy.",
                policy_version="0.1.0",
            )

        # 3. Actions requiring approval
        if (
            request.action_kind in APPROVAL_REQUIRED_ACTIONS
            or self._settings.policy.require_approval_for_external
        ):
            idempotency_key = f"act_{uuid.uuid4().hex[:16]}"
            return PolicyDecision(
                request=request,
                verdict=PolicyVerdict.REQUIRE_APPROVAL,
                reason=f"Action '{request.action_kind}' requires explicit user approval before execution.",
                idempotency_key=idempotency_key,
                policy_version="0.1.0",
            )

        return PolicyDecision(
            request=request,
            verdict=PolicyVerdict.ALLOW,
            reason="Action permitted under current policy.",
            policy_version="0.1.0",
        )
