"""Daily Review flow implementation.

The Daily Review is the user's explicit control surface for reviewing,
accepting, correcting, rejecting, explaining, exporting, and deleting proposed
memories before they become durable facts.
"""

from __future__ import annotations

from typing import Any, Optional

from ..audit.log import AuditLog
from ..audit.types import AuditEventType
from ..memory.store import MemoryStore
from ..memory.types import MemoryExport, MemoryRecord


class DailyReviewSession:
    """Coordinates human review of proposed memory items."""

    def __init__(self, store: MemoryStore, audit_log: Optional[AuditLog] = None) -> None:
        self._store = store
        self._audit = audit_log

    def list_pending(self) -> list[MemoryRecord]:
        """List all proposed memory records awaiting user review."""
        return self._store.list_proposed()

    def accept(self, record_id: str) -> MemoryRecord:
        """Approve a proposed memory record."""
        record = self._store.approve(record_id)
        if self._audit:
            self._audit.append(
                AuditEventType.MEMORY_APPROVED,
                actor="owner",
                payload={"record_id": record_id, "subject": record.subject},
            )
        return record

    def reject(self, record_id: str, reason: Optional[str] = None) -> MemoryRecord:
        """Reject a proposed memory record."""
        record = self._store.reject(record_id, reason=reason)
        if self._audit:
            self._audit.append(
                AuditEventType.MEMORY_REJECTED,
                actor="owner",
                payload={"record_id": record_id, "reason": reason},
            )
        return record

    def edit(
        self,
        record_id: str,
        new_value: str,
        *,
        note: Optional[str] = None,
        actor: str = "owner",
    ) -> MemoryRecord:
        """Correct the value of a proposed or approved memory record."""
        record = self._store.correct(record_id, new_value, note=note, actor=actor)
        if self._audit:
            self._audit.append(
                AuditEventType.MEMORY_CORRECTED,
                actor=actor,
                payload={"record_id": record_id, "new_value": new_value, "note": note},
            )
        return record

    def explain(self, record_id: str) -> dict[str, Any]:
        """Provide transparent source provenance and inference reasoning for a memory item."""
        record = self._store.get(record_id)
        if record is None:
            raise KeyError(f"Memory record {record_id} not found")
        return {
            "id": record.id,
            "subject": record.subject,
            "value": record.value,
            "context": record.context,
            "source_type": record.source_type,
            "source_ref": record.source_ref,
            "observed_or_inferred": record.observed_or_inferred.value,
            "confidence": record.confidence,
            "profile_scope": record.profile_scope.value,
            "sensitivity": record.sensitivity.value,
            "data_class": record.data_class.value,
            "model_version": record.model_version,
            "created_at": record.created_at.isoformat(),
            "status": record.status.value,
            "explanation": (
                f"Proposed as {record.observed_or_inferred.value} fact from "
                f"'{record.source_type}' (ref: {record.source_ref or 'direct'}) "
                f"with {int(record.confidence * 100)}% confidence."
            ),
        }

    def delete(self, record_id: str) -> MemoryRecord:
        """Tombstone and delete a memory record."""
        record = self._store.delete(record_id)
        if self._audit:
            self._audit.append(
                AuditEventType.MEMORY_DELETED,
                actor="owner",
                payload={"record_id": record_id, "subject": record.subject},
            )
        return record

    def export_all(self) -> list[MemoryExport]:
        """Export all non-deleted memories for portable backup."""
        return self._store.export_all()
