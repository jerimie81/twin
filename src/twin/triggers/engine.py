"""Explicit trigger engine for safe simulated local alerts with cancellation and anti-spoofing."""

from __future__ import annotations

import time
import uuid
from datetime import datetime, timezone
from typing import Optional

from ..audit.log import AuditLog
from ..audit.types import AuditEventType
from .types import TriggerEvent, TriggerStatus, TriggerType


class ExplicitTriggerEngine:
    """Manages explicit trigger events, cancellation countdowns, and simulated local alarms."""

    def __init__(self, audit_log: Optional[AuditLog] = None, countdown_seconds: int = 10) -> None:
        self.audit = audit_log or AuditLog()
        self.countdown_seconds = countdown_seconds
        self._triggers: dict[str, TriggerEvent] = {}
        self._user_trigger_timestamps: dict[str, list[float]] = {}  # user_id -> list of epoch timestamps

    def initiate_trigger(
        self,
        trigger_type: TriggerType,
        user_id: str,
        phrase_or_device: str,
        *,
        is_synthetic_voice: bool = False,
        is_background_media: bool = False,
    ) -> TriggerEvent:
        """Initiate an explicit alert with anti-spoofing checks, rate limiting, and cancellation countdown."""
        trigger_id = f"trig_{uuid.uuid4().hex[:12]}"

        # 1. Anti-spoofing / Distractor checks
        if is_synthetic_voice or is_background_media:
            reason = "Voice trigger rejected: detected synthetic playback or background media audio."
            event = TriggerEvent(
                trigger_id=trigger_id,
                trigger_type=trigger_type,
                user_id=user_id,
                phrase_or_device=phrase_or_device,
                status=TriggerStatus.DENIED,
                countdown_seconds=0,
                is_live_emergency_call=False,
                denial_reason=reason,
            )
            self._triggers[trigger_id] = event
            self.audit.append(
                AuditEventType.POLICY_DECISION,
                actor="system",
                payload={"action": "trigger_denied", "reason": reason, "trigger_id": trigger_id},
            )
            return event

        # 2. Rate limiting (max 3 triggers per 60 seconds per user)
        now_ts = time.time()
        timestamps = self._user_trigger_timestamps.setdefault(user_id, [])
        timestamps = [t for t in timestamps if now_ts - t < 60.0]
        self._user_trigger_timestamps[user_id] = timestamps

        if len(timestamps) >= 3:
            reason = "Rate limit exceeded: maximum 3 triggers per minute."
            event = TriggerEvent(
                trigger_id=trigger_id,
                trigger_type=trigger_type,
                user_id=user_id,
                phrase_or_device=phrase_or_device,
                status=TriggerStatus.DENIED,
                countdown_seconds=0,
                is_live_emergency_call=False,
                denial_reason=reason,
            )
            self._triggers[trigger_id] = event
            return event

        timestamps.append(now_ts)

        # 3. Enter countdown mode
        event = TriggerEvent(
            trigger_id=trigger_id,
            trigger_type=trigger_type,
            user_id=user_id,
            phrase_or_device=phrase_or_device,
            status=TriggerStatus.COUNTDOWN,
            countdown_seconds=self.countdown_seconds,
            is_live_emergency_call=False,
        )
        self._triggers[trigger_id] = event

        self.audit.append(
            AuditEventType.REVIEW_ACTION,
            actor=user_id,
            payload={"action": "trigger_countdown_started", "trigger_id": trigger_id, "type": trigger_type.value},
        )
        return event

    def cancel_trigger(self, trigger_id: str, user_id: str, reason: str = "user_canceled") -> TriggerEvent:
        """Cancel an active trigger within the countdown window."""
        event = self._get_trigger(trigger_id)
        if event.status != TriggerStatus.COUNTDOWN:
            raise ValueError(f"Trigger {trigger_id} is in status '{event.status.value}', cannot cancel.")

        event.status = TriggerStatus.CANCELED
        event.canceled_at = datetime.now(timezone.utc)

        self.audit.append(
            AuditEventType.REVIEW_ACTION,
            actor=user_id,
            payload={"action": "trigger_canceled", "trigger_id": trigger_id, "reason": reason},
        )
        return event

    def confirm_and_sound_local_test_alarm(self, trigger_id: str) -> TriggerEvent:
        """Confirm trigger and sound local test alarm (NO LIVE 911/PSAP DISPATCH)."""
        event = self._get_trigger(trigger_id)
        if event.status not in (TriggerStatus.COUNTDOWN, TriggerStatus.INITIATED):
            raise ValueError(f"Trigger {trigger_id} is in status '{event.status.value}', cannot confirm.")

        event.status = TriggerStatus.CONFIRMED_SIMULATED
        event.confirmed_at = datetime.now(timezone.utc)
        event.test_alarm_sounded = True
        event.is_live_emergency_call = False  # Hard safety guarantee

        self.audit.append(
            AuditEventType.POLICY_DECISION,
            actor="system",
            payload={"action": "local_test_alarm_sounded", "trigger_id": trigger_id, "live_dispatch": False},
        )
        return event

    def get_trigger(self, trigger_id: str) -> Optional[TriggerEvent]:
        return self._triggers.get(trigger_id)

    def _get_trigger(self, trigger_id: str) -> TriggerEvent:
        if trigger_id not in self._triggers:
            raise KeyError(f"Trigger {trigger_id} not found")
        return self._triggers[trigger_id]
