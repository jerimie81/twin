from twin.perception.anomaly import AnomalyDetector
from twin.perception.types import AnomalySeverity, AnomalyType


def test_acoustic_anomaly_detection():
    detector = AnomalyDetector(confidence_threshold=0.70)

    # Smoke alarm
    alert_smoke = detector.evaluate_acoustic_signal("T3 smoke detector continuous alarm", confidence=0.92)
    assert alert_smoke is not None
    assert alert_smoke.anomaly_type == AnomalyType.ACOUSTIC_ALARM
    assert alert_smoke.severity == AnomalySeverity.HIGH
    assert alert_smoke.is_alert_only is True
    assert alert_smoke.action_taken == "local_notification_only"

    # Water leak sound
    alert_water = detector.evaluate_acoustic_signal("Pipe water leak sound", confidence=0.88)
    assert alert_water is not None
    assert alert_water.anomaly_type == AnomalyType.WATER_LEAK_SOUND

    # Glass shatter
    alert_glass = detector.evaluate_acoustic_signal("Glass break shatter noise", confidence=0.85)
    assert alert_glass is not None
    assert alert_glass.anomaly_type == AnomalyType.GLASS_BREAK_SOUND

    # Ambient non-anomaly
    non_alert = detector.evaluate_acoustic_signal("Regular ambient conversation", confidence=0.30)
    assert non_alert is None


def test_property_sensor_anomaly():
    detector = AnomalyDetector()

    # Door left open for 20 minutes (1200 seconds)
    alert_door = detector.evaluate_property_sensor("door_contact", value="open", duration_seconds=1200)
    assert alert_door is not None
    assert alert_door.anomaly_type == AnomalyType.DOOR_LEFT_OPEN
    assert alert_door.is_alert_only is True

    # Door open for only 1 minute (60 seconds) -> no alert
    alert_door_short = detector.evaluate_property_sensor("door_contact", value="open", duration_seconds=60)
    assert alert_door_short is None

    # Temperature anomaly
    alert_temp = detector.evaluate_property_sensor("temperature", value=50.0)
    assert alert_temp is not None
    assert alert_temp.anomaly_type == AnomalyType.TEMPERATURE_OUT_OF_BOUNDS
