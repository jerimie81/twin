import pytest
from twin.appliance.accessibility import (
    AccessibleFeedbackEngine,
    AcousticCueType,
)
from twin.appliance.roles import (
    AppliancePermission,
    ApplianceRBAC,
    ApplianceRole,
)
from twin.appliance.routine import (
    RoutineBaselineTracker,
)


def test_appliance_rbac_permissions():
    rbac = ApplianceRBAC()

    # Resident user
    rbac.register_user("res_01", "Alice Resident", ApplianceRole.RESIDENT)
    can_review, _ = rbac.check_permission("res_01", AppliancePermission.PERFORM_DAILY_REVIEW)
    assert can_review is True

    can_network, _ = rbac.check_permission("res_01", AppliancePermission.CONFIGURE_NETWORK)
    assert can_network is False

    # Admin user
    rbac.register_user("adm_01", "Bob Admin", ApplianceRole.DEVICE_ADMINISTRATOR)
    can_adm_net, _ = rbac.check_permission("adm_01", AppliancePermission.CONFIGURE_NETWORK)
    assert can_adm_net is True

    # User revocation
    rbac.revoke_user("adm_01")
    revoked_net, msg = rbac.check_permission("adm_01", AppliancePermission.CONFIGURE_NETWORK)
    assert revoked_net is False
    assert "deactivated" in msg.lower()


def test_routine_baseline_tracker_and_alerts():
    tracker = RoutineBaselineTracker(z_threshold=2.5, min_samples_for_alert=5)

    # Initial samples: calibration phase (suppressed alerts)
    for hour in [7.0, 7.1, 6.9, 7.2]:
        alert = tracker.record_observation("morning_wake_hour", hour)
        assert alert is not None
        assert alert.is_alert_suppressed is True

    # 5th sample (normal)
    normal_alert = tracker.record_observation("morning_wake_hour", 7.05)
    assert normal_alert is None  # no alert emitted

    # Anomaly observation (e.g. 11.5 AM wake time -> major deviation)
    anomaly_alert = tracker.record_observation("morning_wake_hour", 11.5)
    assert anomaly_alert is not None
    assert anomaly_alert.is_alert_suppressed is False
    assert anomaly_alert.z_score > 2.5
    assert anomaly_alert.is_emergency_call is False  # Never autonomous 911

    summary = tracker.alert_burden_summary
    assert summary["total_emitted"] >= 1
    assert summary["total_suppressed"] == 4


def test_accessible_feedback_engine():
    info_notif = AccessibleFeedbackEngine.format_status_notification(
        event_title="Door Chime",
        details="Front door was opened",
        is_warning=False,
    )
    assert info_notif.acoustic_cue == AcousticCueType.INFO
    assert "Notice:" in info_notif.spoken_narrative

    warn_notif = AccessibleFeedbackEngine.format_status_notification(
        event_title="Water Leak",
        details="Moisture detected in laundry area",
        is_warning=True,
    )
    assert warn_notif.acoustic_cue == AcousticCueType.WARNING
    assert "[!] WARNING:" in warn_notif.high_contrast_text
