"""Wake-word detector with hardware mute and operating mode privacy invariants."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field

from ..config.settings import OperatingMode
from .types import PrivacyIndicatorState


class WakeWordEvent(BaseModel):
    """Wake word detection event."""
    model_config = ConfigDict(extra="forbid")

    detected: bool
    phrase: str
    confidence: float = Field(default=0.0, ge=0.0, le=1.0)
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    indicator_state: PrivacyIndicatorState


class WakeWordDetector:
    """Wake-word detector enforcing hard privacy mute and sleep/off state invariants."""

    def __init__(
        self,
        wake_phrase: str = "hey twin",
        threshold: float = 0.75,
    ) -> None:
        self.wake_phrase = wake_phrase.lower()
        self.threshold = threshold
        self.hardware_mute: bool = False
        self.operating_mode: OperatingMode = OperatingMode.ACTIVE
        self.indicator_state: PrivacyIndicatorState = PrivacyIndicatorState.IDLE

    def set_hardware_mute(self, is_muted: bool) -> None:
        """Toggle hardware privacy mute switch."""
        self.hardware_mute = is_muted
        if is_muted:
            self.indicator_state = PrivacyIndicatorState.MUTED_HARDWARE
        else:
            self.indicator_state = PrivacyIndicatorState.IDLE

    def set_operating_mode(self, mode: OperatingMode) -> None:
        """Update system operating mode."""
        self.operating_mode = mode
        if mode in (OperatingMode.OFF, OperatingMode.SLEEP):
            self.indicator_state = PrivacyIndicatorState.IDLE

    def process_audio(self, audio_or_text: str) -> WakeWordEvent:
        """Process incoming audio/text for wake phrase while enforcing mute/mode invariants."""
        # Invariant 1: Hardware mute unconditionally blocks detection and recording
        if self.hardware_mute:
            self.indicator_state = PrivacyIndicatorState.MUTED_HARDWARE
            return WakeWordEvent(
                detected=False,
                phrase="",
                confidence=0.0,
                indicator_state=self.indicator_state,
            )

        # Invariant 2: SLEEP or OFF mode prohibits passive listening / capture
        if self.operating_mode in (OperatingMode.OFF, OperatingMode.SLEEP):
            self.indicator_state = PrivacyIndicatorState.IDLE
            return WakeWordEvent(
                detected=False,
                phrase="",
                confidence=0.0,
                indicator_state=self.indicator_state,
            )

        cleaned = audio_or_text.lower().strip()
        if self.wake_phrase in cleaned or "twin" in cleaned.split():
            self.indicator_state = PrivacyIndicatorState.LISTENING
            return WakeWordEvent(
                detected=True,
                phrase=self.wake_phrase,
                confidence=0.95,
                indicator_state=self.indicator_state,
            )

        self.indicator_state = PrivacyIndicatorState.IDLE
        return WakeWordEvent(
            detected=False,
            phrase="",
            confidence=0.0,
            indicator_state=self.indicator_state,
        )
