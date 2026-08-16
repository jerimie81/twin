"""Domain types for explicit user trigger research and local test alarm simulations."""

from __future__ import annotations

from datetime import datetime, timezone
from enum import Enum
from typing import Any, Optional

from pydantic import BaseModel, ConfigDict, Field


class TriggerType(str, Enum):
    VOICE_PHRASE = "voice_phrase"
    BLE_BUTTON_PRESS = "ble_button_press"
    MANUAL_UI = "manual_ui"


class TriggerStatus(str, Enum):
    INITIATED = "initiated"
    COUNTDOWN = "countdown"
    CANCELED = "canceled"
    CONFIRMED_SIMULATED = "confirmed_simulated"
    DENIED = "denied"


class TriggerEvent(BaseModel):
    """An explicit user-triggered alert event."""
    model_config = ConfigDict(extra="forbid")

    trigger_id: str
    trigger_type: TriggerType
    user_id: str
    phrase_or_device: str
    status: TriggerStatus
    countdown_seconds: int = 10
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    canceled_at: Optional[datetime] = None
    confirmed_at: Optional[datetime] = None
    test_alarm_sounded: bool = False
    is_live_emergency_call: bool = False  # Strictly False in all prototypes
    denial_reason: Optional[str] = None
