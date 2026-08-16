"""Routine baseline tracking, deviation scoring, and caregiver alert burden management."""

from __future__ import annotations

import math
from datetime import datetime, timezone
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class RoutineObservation(BaseModel):
    """Daily or periodic aggregated activity metric (e.g. morning motion onset hour)."""
    model_config = ConfigDict(extra="forbid")

    observation_id: str
    metric_name: str
    observed_value: float
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class RoutineDeviationAlert(BaseModel):
    """Calibrated deviation notification with uncertainty scores and zero emergency escalation."""
    model_config = ConfigDict(extra="forbid")

    alert_id: str
    metric_name: str
    observed_value: float
    baseline_mean: float
    z_score: float
    uncertainty_score: float
    is_alert_suppressed: bool
    suppression_reason: Optional[str] = None
    is_emergency_call: bool = False  # Hard invariant: never autonomous 911


class RoutineBaselineTracker:
    """Calculates running mean, standard deviation, and calibrated alert thresholds."""

    def __init__(self, z_threshold: float = 2.5, min_samples_for_alert: int = 5) -> None:
        self.z_threshold = z_threshold
        self.min_samples_for_alert = min_samples_for_alert
        self._history: dict[str, list[float]] = {}
        self._total_alerts_emitted: int = 0
        self._total_alerts_suppressed: int = 0

    def record_observation(self, metric_name: str, value: float) -> Optional[RoutineDeviationAlert]:
        """Record an activity metric, evaluate against historical baseline, and compute alert."""
        if metric_name not in self._history:
            self._history[metric_name] = []

        history = self._history[metric_name]
        history.append(value)

        if len(history) < self.min_samples_for_alert:
            # Baseline calibration period: suppress alerts due to high uncertainty
            self._total_alerts_suppressed += 1
            return RoutineDeviationAlert(
                alert_id=f"dev-{len(history)}",
                metric_name=metric_name,
                observed_value=value,
                baseline_mean=value,
                z_score=0.0,
                uncertainty_score=1.0,
                is_alert_suppressed=True,
                suppression_reason=f"Insufficient baseline samples ({len(history)}/{self.min_samples_for_alert}).",
            )

        mean = sum(history[:-1]) / (len(history) - 1)
        variance = sum((x - mean) ** 2 for x in history[:-1]) / max(1, len(history) - 2)
        std_dev = math.sqrt(variance) if variance > 0.001 else 0.001

        z_score = abs(value - mean) / std_dev
        uncertainty = 1.0 / math.sqrt(len(history))

        if z_score > self.z_threshold:
            self._total_alerts_emitted += 1
            return RoutineDeviationAlert(
                alert_id=f"dev-sig-{len(history)}",
                metric_name=metric_name,
                observed_value=value,
                baseline_mean=round(mean, 2),
                z_score=round(z_score, 2),
                uncertainty_score=round(uncertainty, 3),
                is_alert_suppressed=False,
            )

        return None

    @property
    def alert_burden_summary(self) -> dict[str, int]:
        return {
            "total_emitted": self._total_alerts_emitted,
            "total_suppressed": self._total_alerts_suppressed,
        }
