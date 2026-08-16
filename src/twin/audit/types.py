"""Append-only audit log.

Every meaningful system event writes an immutable record. Entries are hash-
chained so any tampering is detectable. The chain head is the canonical
integrity state.
"""

from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from enum import Enum
from typing import Any, Optional

from pydantic import BaseModel, ConfigDict, Field


class AuditEventType(str, Enum):
    PROVIDER_CALL = "provider_call"
    MEMORY_PROPOSED = "memory_proposed"
    MEMORY_APPROVED = "memory_approved"
    MEMORY_CORRECTED = "memory_corrected"
    MEMORY_REJECTED = "memory_rejected"
    MEMORY_EXPIRED = "memory_expired"
    MEMORY_EXPORTED = "memory_exported"
    MEMORY_DELETED = "memory_deleted"
    ROUTING_DECISION = "routing_decision"
    POLICY_DECISION = "policy_decision"
    PROVIDER_FAIL_CLOSED = "provider_fail_closed"
    MODE_INDICATOR = "mode_indicator"
    REVIEW_ACTION = "review_action"


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


def _canonical_json(payload: dict[str, Any]) -> str:
    """Deterministic JSON for hashing (sorted keys, no extras)."""
    return json.dumps(payload, sort_keys=True, separators=(",", ":"), default=str)


def compute_event_hash(prev_hash: str, body: dict[str, Any]) -> str:
    """Compute the SHA-256 hash for a new audit event."""
    payload = {"prev": prev_hash, "body": body}
    return hashlib.sha256(_canonical_json(payload).encode("utf-8")).hexdigest()


class AuditEvent(BaseModel):
    """An immutable audit record. Hash-chained to the previous event."""
    model_config = ConfigDict(extra="forbid")

    id: str
    timestamp: datetime = Field(default_factory=_utcnow)
    event_type: AuditEventType
    actor: str = "system"
    profile: Optional[str] = None
    provider: Optional[str] = None
    model: Optional[str] = None
    payload: dict[str, Any] = Field(default_factory=dict)
    prev_hash: str = "0" * 64
    hash: str = ""

    def finalize(self, prev_hash: str) -> None:
        body = self.model_dump(mode="json", exclude={"hash"})
        self.prev_hash = prev_hash
        self.hash = compute_event_hash(prev_hash, body)
