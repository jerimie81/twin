"""Alert-only property and acoustic anomaly detection.

Enforces the non-negotiable safety invariant: passive perception must NEVER
autonomously trigger emergency response, physical lock actuation, or property control.
"""

from __future__ import annotations

import uuid
from typing import Any, Optional

from .types import AnomalyAlert, AnomalySeverity, AnomalyType


class AnomalyDetector:
    """Evaluates sensor telemetry for acoustic and property anomalies."""

    def __init__(self, confidence_threshold: float = 0.70) -> None:
        self.confidence_threshold = confidence_threshold
        self._alerts: list[AnomalyAlert] = []

    def evaluate_acoustic_signal(
        self,
        sound_pattern: str,
        confidence: float,
        condition_metadata: Optional[dict[str, Any]] = None,
    ) -> Optional[AnomalyAlert]:
        """Detect acoustic anomalies (e.g. smoke alarm pattern, water leak sound)."""
        if confidence < self.confidence_threshold:
            return None

        pattern_lower = sound_pattern.lower()
        anomaly_type: Optional[AnomalyType] = None
        severity = AnomalySeverity.MEDIUM

        if "smoke" in pattern_lower or "alarm" in pattern_lower or "siren" in pattern_lower:
            anomaly_type = AnomalyType.ACOUSTIC_ALARM
            severity = AnomalySeverity.HIGH
        elif "water" in pattern_lower or "leak" in pattern_lower or "dripping" in pattern_lower:
            anomaly_type = AnomalyType.WATER_LEAK_SOUND
            severity = AnomalySeverity.MEDIUM
        elif "glass" in pattern_lower or "shatter" in pattern_lower:
            anomaly_type = AnomalyType.GLASS_BREAK_SOUND
            severity = AnomalySeverity.MEDIUM

        if anomaly_type is None:
            return None

        alert = AnomalyAlert(
            alert_id=f"alert_{uuid.uuid4().hex[:12]}",
            anomaly_type=anomaly_type,
            severity=severity,
            confidence=confidence,
            description=f"Acoustic anomaly detected: {sound_pattern}",
            sensor_ref="mic_acoustic_monitor",
            is_alert_only=True,
            action_taken="local_notification_only",
            condition_metadata=condition_metadata or {},
        )
        self._alerts.append(alert)
        return alert

    def evaluate_property_sensor(
        self,
        sensor_type: str,
        value: Any,
        duration_seconds: int = 0,
        condition_metadata: Optional[dict[str, Any]] = None,
    ) -> Optional[AnomalyAlert]:
        """Detect property anomalies (e.g. door left open > 15 mins, extreme temperature)."""
        anomaly_type: Optional[AnomalyType] = None
        severity = AnomalySeverity.LOW
        desc = ""

        if sensor_type == "door_contact" and value == "open" and duration_seconds > 900:
            anomaly_type = AnomalyType.DOOR_LEFT_OPEN
            severity = AnomalySeverity.LOW
            desc = f"Door has been left open for {duration_seconds // 60} minutes."
        elif sensor_type == "temperature":
            temp_c = float(value)
            if temp_c > 45.0 or temp_c < 5.0:
                anomaly_type = AnomalyType.TEMPERATURE_OUT_OF_BOUNDS
                severity = AnomalySeverity.MEDIUM
                desc = f"Temperature anomaly: {temp_c}°C is outside normal bounds."

        if anomaly_type is None:
            return None

        alert = AnomalyAlert(
            alert_id=f"alert_{uuid.uuid4().hex[:12]}",
            anomaly_type=anomaly_type,
            severity=severity,
            confidence=0.99,
            description=desc,
            sensor_ref=f"property_sensor_{sensor_type}",
            is_alert_only=True,
            action_taken="local_notification_only",
            condition_metadata=condition_metadata or {},
        )
        self._alerts.append(alert)
        return alert

    def list_alerts(self) -> list[AnomalyAlert]:
        return list(self._alerts)
