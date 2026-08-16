"""SQLite-backed durable storage for MemoryRecord lifecycle with WAL mode and forensic scrubbing."""

from __future__ import annotations

import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

from twin.memory.types import MemoryRecord, MemoryStatus


class SQLiteMemoryStore:
    """Durable SQLite storage engine for Twin memory records."""

    def __init__(self, db_path: str | Path = ":memory:") -> None:
        self.db_path = str(db_path)
        self.conn = sqlite3.connect(self.db_path)
        self.conn.row_factory = sqlite3.Row
        self._init_db()

    def _init_db(self) -> None:
        with self.conn:
            if self.db_path != ":memory:":
                self.conn.execute("PRAGMA journal_mode=WAL;")
            self.conn.execute("""
                CREATE TABLE IF NOT EXISTS memory_records (
                    id TEXT PRIMARY KEY,
                    subject TEXT NOT NULL,
                    value TEXT NOT NULL,
                    context TEXT NOT NULL,
                    source_type TEXT NOT NULL,
                    source_ref TEXT NOT NULL,
                    observed_or_inferred TEXT NOT NULL,
                    profile_scope TEXT NOT NULL,
                    sensitivity TEXT NOT NULL,
                    consent_scope TEXT NOT NULL,
                    confidence REAL NOT NULL,
                    created_at TEXT NOT NULL,
                    expires_at TEXT,
                    status TEXT NOT NULL,
                    correction_history TEXT NOT NULL,
                    model_version TEXT NOT NULL,
                    deletion_tombstone INTEGER NOT NULL DEFAULT 0,
                    data_json TEXT NOT NULL
                );
            """)
            self.conn.execute("CREATE INDEX IF NOT EXISTS idx_mem_status ON memory_records(status);")
            self.conn.execute("CREATE INDEX IF NOT EXISTS idx_mem_profile ON memory_records(profile_scope);")

    def save(self, record: MemoryRecord) -> None:
        """Insert or update a memory record."""
        data_json = record.model_dump_json()
        with self.conn:
            self.conn.execute(
                """
                INSERT OR REPLACE INTO memory_records (
                    id, subject, value, context, source_type, source_ref,
                    observed_or_inferred, profile_scope, sensitivity,
                    consent_scope, confidence, created_at, expires_at,
                    status, correction_history, model_version,
                    deletion_tombstone, data_json
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?);
                """,
                (
                    record.id,
                    record.subject,
                    record.value,
                    record.context,
                    str(record.source_type),
                    record.source_ref,
                    record.observed_or_inferred.value,
                    record.profile_scope.value,
                    record.sensitivity.value,
                    str(record.consent_scope),
                    record.confidence,
                    record.created_at.isoformat(),
                    record.expires_at.isoformat() if record.expires_at else None,
                    record.status.value,
                    json.dumps([c.model_dump() for c in record.correction_history]),
                    record.model_version,
                    1 if record.deletion_tombstone else 0,
                    data_json,
                ),
            )

    def get(self, record_id: str) -> Optional[MemoryRecord]:
        """Fetch a record by ID."""
        cur = self.conn.execute("SELECT data_json FROM memory_records WHERE id = ?;", (record_id,))
        row = cur.fetchone()
        if not row:
            return None
        return MemoryRecord.model_validate_json(row["data_json"])

    def list_all(self, include_deleted: bool = False) -> list[MemoryRecord]:
        """List memory records."""
        if include_deleted:
            cur = self.conn.execute("SELECT data_json FROM memory_records ORDER BY created_at ASC;")
        else:
            cur = self.conn.execute(
                "SELECT data_json FROM memory_records WHERE deletion_tombstone = 0 ORDER BY created_at ASC;"
            )
        return [MemoryRecord.model_validate_json(row["data_json"]) for row in cur.fetchall()]

    def tombstone(self, record_id: str) -> bool:
        """Mark record as deleted with tombstone timestamp."""
        rec = self.get(record_id)
        if not rec:
            return False
        rec.status = MemoryStatus.DELETED
        rec.deletion_tombstone = datetime.now(timezone.utc)
        self.save(rec)
        return True

    def hard_delete_and_scrub(self, record_id: str) -> bool:
        """Completely purge record from disk and run forensic zero-residue scrub."""
        with self.conn:
            cur = self.conn.execute("DELETE FROM memory_records WHERE id = ?;", (record_id,))
            if cur.rowcount == 0:
                return False
        self.vacuum_scrub()
        return True

    def vacuum_scrub(self) -> None:
        """Force SQLite vacuum to clear unallocated free pages and prevent forensic residue."""
        self.conn.execute("VACUUM;")

    def close(self) -> None:
        self.conn.close()
