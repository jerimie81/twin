"""Emergency pilot governance, certified drill frameworks, and deployment gates."""

from __future__ import annotations

from typing import Any, Optional

from pydantic import BaseModel, ConfigDict, Field


class DrillSpecification(BaseModel):
    """Specification for an authorized drill in a certified test facility."""
    model_config = ConfigDict(extra="forbid")

    drill_id: str
    facility_name: str
    is_certified_environment: bool = True
    simulated_latitude: float
    simulated_longitude: float
    callback_number: str
    ai_disclosure_text: str = "[AUTOMATED AI NOTIFICATION - DRILL TEST ONLY]"
    participants: list[str] = Field(default_factory=list)


class HandoffEnvelope(BaseModel):
    """Structured contract for simulated dispatcher handoff messages."""
    model_config = ConfigDict(extra="forbid")

    envelope_id: str
    drill_id: str
    timestamp_utc: str
    ai_disclosed: bool = True
    caller_identification: str
    location_payload: dict[str, Any]
    incident_summary: str
    callback_info: str
    is_simulation: bool = True


class EmergencyGateValidator:
    """Enforces non-negotiable safety gates before any pilot or emergency behavior can execute."""

    @classmethod
    def validate_pilot_execution(
        cls,
        drill: DrillSpecification,
        is_live_network: bool = False,
    ) -> tuple[bool, str]:
        """Validate if a drill can proceed. Live network execution is unconditionally blocked in prototype."""
        if is_live_network:
            return False, "GATE VIOLATION: Live emergency network execution is prohibited in prototype."

        if not drill.is_certified_environment:
            return False, "GATE VIOLATION: Drill must take place in a certified test environment."

        if not drill.ai_disclosure_text or "[AUTOMATED" not in drill.ai_disclosure_text:
            return False, "GATE VIOLATION: Automated AI disclosure text is mandatory."

        return True, "Drill validated for simulated test environment."
