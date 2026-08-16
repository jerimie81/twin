"""SQLite-backed append-only audit log with cryptographic hash-chaining."""

from __future__ import annotations

import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional
from uuid import uuid4

from twin.audit.types import AuditEvent, AuditEventType, compute_event_hash


class SQLiteAuditLog:
    """Persistent audit log backed by SQLite with tamper-evident SHA-256 chaining."""

    GENESIS_HASH = "0" * 64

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
                CREATE TABLE IF NOT EXISTS audit_events (
                    seq INTEGER PRIMARY KEY AUTOINCREMENT,
                    id TEXT UNIQUE NOT NULL,
                    timestamp TEXT NOT NULL,
                    event_type TEXT NOT NULL,
                    actor TEXT NOT NULL,
                    profile TEXT,
                    provider TEXT,
                    model TEXT,
                    payload_json TEXT NOT NULL,
                    prev_hash TEXT NOT NULL,
                    hash TEXT NOT NULL,
                    event_json TEXT NOT NULL
                );
            """)
            self.conn.execute("CREATE INDEX IF NOT EXISTS idx_audit_actor ON audit_events(actor);")
            self.conn.execute("CREATE INDEX IF NOT EXISTS idx_audit_type ON audit_events(event_type);")

    def _get_latest_hash(self) -> str:
        cur = self.conn.execute("SELECT hash FROM audit_events ORDER BY seq DESC LIMIT 1;")
        row = cur.fetchone()
        return row["hash"] if row else self.GENESIS_HASH

    def record_event(
        self,
        actor: str,
        event_type: AuditEventType | str,
        payload: dict[str, Any],
        id: Optional[str] = None,
        profile: Optional[str] = None,
        provider: Optional[str] = None,
        model: Optional[str] = None,
        timestamp: Optional[datetime] = None,
    ) -> AuditEvent:
        """Append an audit event into the immutable cryptographic chain."""
        eid = id or f"evt-{uuid4().hex[:12]}"
        ts = timestamp or datetime.now(timezone.utc)
        etype = event_type if isinstance(event_type, AuditEventType) else AuditEventType(event_type)

        prev_hash = self._get_latest_hash()
        event = AuditEvent(
            id=eid,
            timestamp=ts,
            event_type=etype,
            actor=actor,
            profile=profile,
            provider=provider,
            model=model,
            payload=payload,
            prev_hash=prev_hash,
        )
        event.finalize(prev_hash)
        event_json = event.model_dump_json()

        with self.conn:
            self.conn.execute(
                """
                INSERT INTO audit_events (
                    id, timestamp, event_type, actor, profile, provider, model, payload_json, prev_hash, hash, event_json
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?);
                """,
                (
                    event.id,
                    event.timestamp.isoformat(),
                    event.event_type.value,
                    event.actor,
                    event.profile,
                    event.provider,
                    event.model,
                    json.dumps(event.payload, sort_keys=True),
                    event.prev_hash,
                    event.hash,
                    event_json,
                ),
            )

        return event

    def verify_chain_integrity(self) -> tuple[bool, str]:
        """Validate entire chain hashes sequentially from genesis."""
        cur = self.conn.execute("SELECT * FROM audit_events ORDER BY seq ASC;")
        rows = cur.fetchall()
        expected_prev_hash = self.GENESIS_HASH

        for row in rows:
            event = AuditEvent.model_validate_json(row["event_json"])

            if event.prev_hash != expected_prev_hash:
                return False, f"Hash chain broken at sequence {row['seq']}: expected prev_hash {expected_prev_hash}, found {event.prev_hash}"

            body = event.model_dump(mode="json", exclude={"hash"})
            computed_hash = compute_event_hash(event.prev_hash, body)
            if computed_hash != event.hash:
                return False, f"Tamper detected at sequence {row['seq']}: computed {computed_hash} != stored {event.hash}"

            expected_prev_hash = event.hash

        return True, f"Audit chain verified successfully ({len(rows)} events)."

    def list_events(self, actor: Optional[str] = None, event_type: Optional[str] = None) -> list[AuditEvent]:
        """Query audit events."""
        query = "SELECT event_json FROM audit_events WHERE 1=1"
        params: list[Any] = []
        if actor:
            query += " AND actor = ?"
            params.append(actor)
        if event_type:
            query += " AND event_type = ?"
            params.append(event_type)
        query += " ORDER BY seq ASC;"

        cur = self.conn.execute(query, params)
        return [AuditEvent.model_validate_json(row["event_json"]) for row in cur.fetchall()]

    def close(self) -> None:
        self.conn.close()
