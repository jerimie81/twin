"""Domain types for local perception, audio, sensor streams, and privacy state."""

from __future__ import annotations

from datetime import datetime, timezone
from enum import Enum
from typing import Any, Optional

from pydantic import BaseModel, ConfigDict, Field


class PrivacyIndicatorState(str, Enum):
    IDLE = "idle"
    LISTENING = "listening"
    RECORDING = "recording"
    MUTED_HARDWARE = "muted_hardware"
    MUTED_SOFTWARE = "muted_software"


class SensorType(str, Enum):
    AUDIO_MIC = "audio_mic"
    BLE_BUTTON = "ble_button"
    PROPERTY_ANOMALY = "property_anomaly"
    CAMERA_STAGED = "camera_staged"


class AnomalyType(str, Enum):
    ACOUSTIC_ALARM = "acoustic_alarm"
    WATER_LEAK_SOUND = "water_leak_sound"
    GLASS_BREAK_SOUND = "glass_break_sound"
    DOOR_LEFT_OPEN = "door_left_open"
    TEMPERATURE_OUT_OF_BOUNDS = "temperature_out_of_bounds"


class AnomalySeverity(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class AnomalyAlert(BaseModel):
    """An alert-only anomaly notification. Never autonomously actuates or calls emergency services."""
    model_config = ConfigDict(extra="forbid")

    alert_id: str
    anomaly_type: AnomalyType
    severity: AnomalySeverity
    confidence: float = Field(ge=0.0, le=1.0)
    detected_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    description: str
    sensor_ref: str
    is_alert_only: bool = True
    action_taken: str = "local_notification_only"
    condition_metadata: dict[str, Any] = Field(default_factory=dict)


class ButtonEventKind(str, Enum):
    SINGLE_PRESS = "single_press"
    DOUBLE_PRESS = "double_press"
    LONG_PRESS = "long_press"
    BATTERY_LOW = "battery_low"
    CONNECTION_LOST = "connection_lost"


class BLEButtonEvent(BaseModel):
    """A simulated BLE button event with anti-replay sequence number and device binding."""
    model_config = ConfigDict(extra="forbid")

    event_id: str
    device_id: str
    owner_id: str
    event_kind: ButtonEventKind
    sequence_number: int = Field(ge=0)
    battery_percentage: int = Field(ge=0, le=100)
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    nonce: str
