"""Audit log implementation. Append-only with hash chain verification."""

from __future__ import annotations

import threading
import uuid
from typing import Iterable, Optional

from .types import AuditEvent, AuditEventType, compute_event_hash


class AuditLog:
    """In-memory append-only audit log with hash-chain integrity.

    In production this would be backed by durable storage; for Phase 1 the
    interface is the contract and the in-memory list is sufficient.
    """

    def __init__(self) -> None:
        self._events: list[AuditEvent] = []
        self._lock = threading.Lock()
        self._head: str = "0" * 64

    @property
    def head(self) -> str:
        return self._head

    @property
    def events(self) -> list[AuditEvent]:
        return list(self._events)

    def append(
        self,
        event_type: AuditEventType,
        *,
        actor: str = "system",
        profile: Optional[str] = None,
        provider: Optional[str] = None,
        model: Optional[str] = None,
        payload: Optional[dict] = None,
    ) -> AuditEvent:
        with self._lock:
            event = AuditEvent(
                id=str(uuid.uuid4()),
                event_type=event_type,
                actor=actor,
                profile=profile,
                provider=provider,
                model=model,
                payload=dict(payload or {}),
                prev_hash=self._head,
            )
            event.finalize(self._head)
            self._events.append(event)
            self._head = event.hash
            return event

    def verify(self) -> tuple[bool, Optional[str]]:
        """Verify the entire chain. Returns (ok, error_message)."""
        prev = "0" * 64
        for event in self._events:
            body = event.model_dump(mode="json", exclude={"hash"})
            expected = compute_event_hash(prev, body)
            if event.prev_hash != prev or event.hash != expected:
                return False, f"chain broken at event {event.id}"
            prev = event.hash
        return True, None

    def filter(
        self,
        *,
        event_type: Optional[AuditEventType] = None,
        profile: Optional[str] = None,
        provider: Optional[str] = None,
        actor: Optional[str] = None,
    ) -> Iterable[AuditEvent]:
        for event in self._events:
            if event_type is not None and event.event_type != event_type:
                continue
            if profile is not None and event.profile != profile:
                continue
            if provider is not None and event.provider != provider:
                continue
            if actor is not None and event.actor != actor:
                continue
            yield event
