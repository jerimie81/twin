"""Perception package: local STT/TTS, wake-word, BLE buttons, anomalies, and retention."""

from .anomaly import AnomalyDetector
from .ble_button import BLEButtonManager
from .retention import BufferedSensorItem, SensorRetentionManager
from .stt import BaseSTT, MockSTT, STTResult
from .tts import BaseTTS, MockTTS, TTSResult
from .types import (
    AnomalyAlert,
    AnomalySeverity,
    AnomalyType,
    BLEButtonEvent,
    ButtonEventKind,
    PrivacyIndicatorState,
    SensorType,
)
from .wakeword import WakeWordDetector, WakeWordEvent

__all__ = [
    "AnomalyAlert",
    "AnomalyDetector",
    "AnomalySeverity",
    "AnomalyType",
    "BLEButtonEvent",
    "BLEButtonManager",
    "BaseSTT",
    "BaseTTS",
    "BufferedSensorItem",
    "ButtonEventKind",
    "MockSTT",
    "MockTTS",
    "PrivacyIndicatorState",
    "STTResult",
    "SensorRetentionManager",
    "SensorType",
    "TTSResult",
    "WakeWordDetector",
    "WakeWordEvent",
]
