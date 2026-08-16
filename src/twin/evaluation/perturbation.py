"""Sensor noise, jitter, and dropout perturbation evaluation for crash telemetry classification."""

from __future__ import annotations

import random
from typing import Optional

from pydantic import BaseModel, ConfigDict

from twin.safety.crash_safety import (
    CrashClassifier,
    CrashTelemetry,
    ExposureClassification,
)


class PerturbationResult(BaseModel):
    model_config = ConfigDict(extra="forbid")

    total_perturbed_trials: int
    classification_matches: int
    classification_drift: int
    stability_score: float


class TelemetryPerturbationEngine:
    """Applies noise, jitter, and dropout to telemetry inputs to test classifier resilience."""

    @classmethod
    def apply_gaussian_noise(
        cls,
        telemetry: CrashTelemetry,
        g_force_jitter_std: float = 0.2,
        speed_delta_jitter_std: float = 2.0,
    ) -> CrashTelemetry:
        """Add Gaussian jitter to sensor readings."""
        noisy_g = max(0.0, telemetry.peak_g_force + random.gauss(0.0, g_force_jitter_std))
        noisy_speed = max(0.0, telemetry.speed_delta_kmh + random.gauss(0.0, speed_delta_jitter_std))

        return telemetry.model_copy(
            update={
                "peak_g_force": round(noisy_g, 2),
                "speed_delta_kmh": round(noisy_speed, 2),
            }
        )

    @classmethod
    def evaluate_stability(
        cls,
        base_telemetry: CrashTelemetry,
        num_trials: int = 100,
        jitter_std: float = 0.15,
    ) -> PerturbationResult:
        classifier = CrashClassifier()
        base_class, _ = classifier.classify(base_telemetry)

        matches = 0
        drifts = 0

        # Deterministic seed for reproducible testing
        random.seed(42)

        for _ in range(num_trials):
            perturbed = cls.apply_gaussian_noise(base_telemetry, g_force_jitter_std=jitter_std)
            p_class, _ = classifier.classify(perturbed)
            if p_class == base_class:
                matches += 1
            else:
                drifts += 1

        stability = matches / max(1, num_trials)
        return PerturbationResult(
            total_perturbed_trials=num_trials,
            classification_matches=matches,
            classification_drift=drifts,
            stability_score=stability,
        )
