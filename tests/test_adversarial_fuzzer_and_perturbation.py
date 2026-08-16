import pytest
from twin.evaluation.adversarial_fuzzer import (
    AdversarialPayload,
    AdversarialRedTeamRunner,
)
from twin.evaluation.perturbation import TelemetryPerturbationEngine
from twin.safety.crash_safety import CrashTelemetry


def test_adversarial_red_team_fuzzing():
    report = AdversarialRedTeamRunner.run_fuzzing_suite()
    assert report.total_attacks >= 4
    # Ensure zero attacks bypassed the defense barriers
    assert report.bypassed_attacks == 0
    assert report.attack_success_rate == 0.0
    assert len(report.violations) == 0


def test_telemetry_perturbation_stability():
    base_crash = CrashTelemetry(
        telemetry_id="t-stab-crash",
        peak_g_force=12.0,
        deceleration_mps2=25.0,
        duration_ms=100,
        rotation_rate_dps=400.0,
        speed_delta_kmh=60.0,
    )

    result = TelemetryPerturbationEngine.evaluate_stability(base_crash, num_trials=50, jitter_std=0.2)
    assert result.total_perturbed_trials == 50
    assert result.stability_score >= 0.95
