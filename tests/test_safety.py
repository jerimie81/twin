import pytest
from twin.safety.crash_safety import (
    CrashClassifier,
    CrashTelemetry,
    ExposureClassification,
    SafetyCaseSignoffs,
)
from twin.safety.pilot_compliance import (
    DrillSpecification,
    EmergencyGateValidator,
    HandoffEnvelope,
)


def test_crash_telemetry_classification():
    classifier = CrashClassifier()

    # Phone drop: high peak G-force, low speed delta, short duration
    phone_drop = CrashTelemetry(
        telemetry_id="t-drop-1",
        peak_g_force=5.5,
        deceleration_mps2=4.0,
        duration_ms=25,
        rotation_rate_dps=180.0,
        speed_delta_kmh=1.2,
    )
    cls_res, conf = classifier.classify(phone_drop)
    assert cls_res == ExposureClassification.PHONE_DROP
    assert conf > 0.90

    # Hard braking: moderate deceleration, significant speed delta, low peak G
    hard_brake = CrashTelemetry(
        telemetry_id="t-brake-1",
        peak_g_force=2.2,
        deceleration_mps2=9.5,
        duration_ms=800,
        rotation_rate_dps=10.0,
        speed_delta_kmh=45.0,
    )
    cls_res, conf = classifier.classify(hard_brake)
    assert cls_res == ExposureClassification.HARD_BRAKING
    assert conf > 0.90

    # Genuine high-energy vehicle crash candidate
    crash = CrashTelemetry(
        telemetry_id="t-crash-1",
        peak_g_force=12.0,
        deceleration_mps2=25.0,
        duration_ms=120,
        rotation_rate_dps=450.0,
        speed_delta_kmh=65.0,
    )
    cls_res, conf = classifier.classify(crash)
    assert cls_res == ExposureClassification.CRASH_CANDIDATE
    assert conf > 0.90

    # Normal motion
    normal = CrashTelemetry(
        telemetry_id="t-normal-1",
        peak_g_force=1.1,
        deceleration_mps2=0.5,
        duration_ms=5000,
        rotation_rate_dps=2.0,
        speed_delta_kmh=0.0,
    )
    cls_res, conf = classifier.classify(normal)
    assert cls_res == ExposureClassification.NORMAL_MOTION


def test_safety_case_signoffs():
    signoffs = SafetyCaseSignoffs(
        operational_lead=True,
        legal_counsel=True,
        security_auditor=True,
        safety_engineer=False,  # missing signoff
        carrier_psap_authority=True,
    )
    assert signoffs.is_fully_authorized() is False

    signoffs.safety_engineer = True
    assert signoffs.is_fully_authorized() is True


def test_emergency_pilot_gate_validation():
    drill = DrillSpecification(
        drill_id="drill-2026-08",
        facility_name="Certified Simulation Range Alpha",
        is_certified_environment=True,
        simulated_latitude=37.7749,
        simulated_longitude=-122.4194,
        callback_number="+15550199",
        participants=["operator_1", "safety_monitor_2"],
    )

    # Valid simulated drill in certified environment
    allowed, msg = EmergencyGateValidator.validate_pilot_execution(drill, is_live_network=False)
    assert allowed is True
    assert "validated" in msg.lower()

    # Attempt live network execution -> strictly blocked
    blocked_live, reason_live = EmergencyGateValidator.validate_pilot_execution(drill, is_live_network=True)
    assert blocked_live is False
    assert "prohibited" in reason_live.lower()

    # Attempt drill in uncertified environment -> blocked
    uncertified_drill = drill.model_copy(update={"is_certified_environment": False})
    blocked_env, reason_env = EmergencyGateValidator.validate_pilot_execution(uncertified_drill, is_live_network=False)
    assert blocked_env is False
    assert "certified" in reason_env.lower()


def test_simulated_dispatcher_handoff_envelope():
    envelope = HandoffEnvelope(
        envelope_id="env-9901",
        drill_id="drill-2026-08",
        timestamp_utc="2026-08-16T05:00:00Z",
        ai_disclosed=True,
        caller_identification="Simulated Twin Client v1.0",
        location_payload={"lat": 37.7749, "lon": -122.4194, "accuracy_m": 5.0},
        incident_summary="Simulated test collision scenario",
        callback_info="+15550199",
        is_simulation=True,
    )

    assert envelope.is_simulation is True
    assert envelope.ai_disclosed is True
    assert envelope.location_payload["accuracy_m"] == 5.0
