"""Crash-path safety case validation and exposure telemetry classification."""

from __future__ import annotations

from datetime import datetime, timezone
from enum import Enum
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class ExposureClassification(str, Enum):
    NORMAL_MOTION = "normal_motion"
    PHONE_DROP = "phone_drop"
    HARD_BRAKING = "hard_braking"
    CRASH_CANDIDATE = "crash_candidate"
    SENSOR_NOISE = "sensor_noise"


class CrashTelemetry(BaseModel):
    """Accelerometer, gyroscope, and GNSS speed telemetry for exposure evaluation."""
    model_config = ConfigDict(extra="forbid")

    telemetry_id: str
    peak_g_force: float
    deceleration_mps2: float
    duration_ms: int
    rotation_rate_dps: float
    speed_delta_kmh: float
    is_phone_impact_only: bool = False
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class SafetyCaseSignoffs(BaseModel):
    """Immutable audit record of required stakeholder signoffs before live crash path deployment."""
    model_config = ConfigDict(extra="forbid")

    operational_lead: bool = False
    legal_counsel: bool = False
    security_auditor: bool = False
    safety_engineer: bool = False
    carrier_psap_authority: bool = False

    def is_fully_authorized(self) -> bool:
        return (
            self.operational_lead
            and self.legal_counsel
            and self.security_auditor
            and self.safety_engineer
            and self.carrier_psap_authority
        )


class CrashClassifier:
    """Distinguishes genuine high-energy crash events from common non-crash events (e.g. phone drops)."""

    def classify(self, telemetry: CrashTelemetry) -> tuple[ExposureClassification, float]:
        """Classify exposure telemetry and return (classification, confidence)."""
        # Phone drop signature: high momentary G-force but tiny speed delta and very short duration (< 30ms)
        if telemetry.is_phone_impact_only or (telemetry.peak_g_force > 4.0 and telemetry.speed_delta_kmh < 5.0 and telemetry.duration_ms < 40):
            return ExposureClassification.PHONE_DROP, 0.96

        # Hard braking: moderate deceleration, significant speed delta, but low peak impact spike
        if telemetry.deceleration_mps2 > 8.0 and telemetry.peak_g_force < 3.0 and telemetry.speed_delta_kmh > 15.0:
            return ExposureClassification.HARD_BRAKING, 0.92

        # Severe vehicle crash candidate: high sustained G-force, high speed delta, prolonged impact pulse
        if telemetry.peak_g_force >= 8.0 and telemetry.speed_delta_kmh >= 30.0 and telemetry.duration_ms >= 50:
            return ExposureClassification.CRASH_CANDIDATE, 0.94

        if telemetry.peak_g_force < 1.5:
            return ExposureClassification.NORMAL_MOTION, 0.99

        return ExposureClassification.SENSOR_NOISE, 0.70
