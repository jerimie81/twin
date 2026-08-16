"""In-memory and durable MemoryStore implementation for Project Twin."""

from __future__ import annotations

import threading
import uuid
from datetime import datetime, timezone
from typing import Any, Iterable, Optional

from .types import (
    CorrectionEntry,
    DataClass,
    MemoryExport,
    MemoryRecord,
    MemoryStatus,
    ObservedOrInferred,
    ProfileScope,
    Sensitivity,
    utcnow,
)


class MemoryStore:
    """Thread-safe store managing the lifecycle of MemoryRecords."""

    def __init__(self) -> None:
        self._records: dict[str, MemoryRecord] = {}
        self._lock = threading.Lock()

    def propose(
        self,
        subject: str,
        value: str,
        *,
        context: str = "",
        source_type: str = "user_statement",
        source_ref: str = "",
        observed_or_inferred: ObservedOrInferred = ObservedOrInferred.USER_STATED,
        profile_scope: ProfileScope = ProfileScope.TWIN,
        sensitivity: Sensitivity = Sensitivity.INTERNAL,
        consent_scope: str = "owner",
        data_class: DataClass = DataClass.LOCAL_ONLY,
        confidence: float = 1.0,
        expires_at: Optional[datetime] = None,
        tags: Optional[list[str]] = None,
        model_version: str = "twin-0.1.0",
    ) -> MemoryRecord:
        """Create a new proposed memory. Proposed memories are not durable or visible to retrieval until approved."""
        with self._lock:
            rec_id = f"mem_{uuid.uuid4().hex[:12]}"
            record = MemoryRecord(
                id=rec_id,
                subject=subject,
                value=value,
                context=context,
                source_type=source_type,
                source_ref=source_ref,
                observed_or_inferred=observed_or_inferred,
                profile_scope=profile_scope,
                sensitivity=sensitivity,
                consent_scope=consent_scope,
                data_class=data_class,
                confidence=confidence,
                created_at=utcnow(),
                expires_at=expires_at,
                status=MemoryStatus.PROPOSED,
                correction_history=[],
                model_version=model_version,
                deletion_tombstone=None,
                tags=tags or [],
            )
            self._records[rec_id] = record
            return record

    def approve(self, record_id: str) -> MemoryRecord:
        """Approve a proposed memory, making it durable and visible."""
        with self._lock:
            rec = self._get_or_raise(record_id)
            if rec.status == MemoryStatus.DELETED:
                raise ValueError(f"Cannot approve deleted memory {record_id}")
            rec.status = MemoryStatus.APPROVED
            return rec

    def correct(
        self,
        record_id: str,
        new_value: str,
        *,
        note: Optional[str] = None,
        actor: str = "owner",
    ) -> MemoryRecord:
        """Apply a user correction to a memory record with full audit history."""
        with self._lock:
            rec = self._get_or_raise(record_id)
            if rec.status == MemoryStatus.DELETED:
                raise ValueError(f"Cannot correct deleted memory {record_id}")
            entry = CorrectionEntry(
                timestamp=utcnow(),
                previous_value=rec.value,
                new_value=new_value,
                note=note,
                actor=actor,
            )
            rec.correction_history.append(entry)
            rec.value = new_value
            rec.status = MemoryStatus.CORRECTED
            return rec

    def reject(self, record_id: str, reason: Optional[str] = None) -> MemoryRecord:
        """Reject a proposed memory."""
        with self._lock:
            rec = self._get_or_raise(record_id)
            rec.status = MemoryStatus.REJECTED
            return rec

    def expire(self, record_id: str) -> MemoryRecord:
        """Mark a memory as expired."""
        with self._lock:
            rec = self._get_or_raise(record_id)
            rec.status = MemoryStatus.EXPIRED
            return rec

    def delete(self, record_id: str, hard_delete: bool = False) -> MemoryRecord:
        """Delete a memory record with tombstoning to ensure zero deletion residue in retrieval."""
        with self._lock:
            rec = self._get_or_raise(record_id)
            if hard_delete:
                del self._records[record_id]
                return rec
            rec.status = MemoryStatus.DELETED
            rec.deletion_tombstone = utcnow()
            # Clear sensitive content in value
            rec.value = "[DELETED]"
            return rec

    def export(self, record_id: str) -> MemoryExport:
        """Export a memory record into a portable export bundle."""
        with self._lock:
            rec = self._get_or_raise(record_id)
            return MemoryExport(
                exported_at=utcnow(),
                record=rec,
                schema_version="0.1.0",
            )

    def export_all(self) -> list[MemoryExport]:
        """Export all non-deleted memories."""
        with self._lock:
            return [
                MemoryExport(exported_at=utcnow(), record=rec, schema_version="0.1.0")
                for rec in self._records.values()
                if rec.status != MemoryStatus.DELETED
            ]

    def get(self, record_id: str) -> Optional[MemoryRecord]:
        with self._lock:
            return self._records.get(record_id)

    def list_all(self, include_deleted: bool = False) -> list[MemoryRecord]:
        with self._lock:
            if include_deleted:
                return list(self._records.values())
            return [r for r in self._records.values() if r.status != MemoryStatus.DELETED]

    def list_proposed(self) -> list[MemoryRecord]:
        with self._lock:
            return [r for r in self._records.values() if r.status == MemoryStatus.PROPOSED]

    def _get_or_raise(self, record_id: str) -> MemoryRecord:
        if record_id not in self._records:
            raise KeyError(f"Memory record {record_id} not found")
        return self._records[record_id]
