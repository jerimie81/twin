import os
import tempfile
import pytest
from twin.audit.types import AuditEvent, AuditEventType
from twin.memory.types import (
    MemoryRecord,
    MemoryStatus,
    ObservedOrInferred,
    ProfileScope,
    Sensitivity,
)
from twin.storage.encryption import SnapshotManager
from twin.storage.sqlite_audit import SQLiteAuditLog
from twin.storage.sqlite_memory import SQLiteMemoryStore


def test_sqlite_memory_store_lifecycle_and_scrub():
    with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as f:
        db_path = f.name

    try:
        store = SQLiteMemoryStore(db_path)

        rec = MemoryRecord(
            id="mem-sql-1",
            subject="Dietary Preference",
            value="Prefers oat milk",
            context="Coffee order conversation",
            source_type="conversation",
            source_ref="conv-001",
            observed_or_inferred=ObservedOrInferred.OBSERVED,
            profile_scope=ProfileScope.TWIN,
            sensitivity=Sensitivity.INTERNAL,
            consent_scope="owner",
            confidence=0.98,
        )

        store.save(rec)
        loaded = store.get("mem-sql-1")
        assert loaded is not None
        assert loaded.subject == "Dietary Preference"
        assert loaded.status == MemoryStatus.PROPOSED

        # Tombstone test
        store.tombstone("mem-sql-1")
        active = store.list_all(include_deleted=False)
        assert len(active) == 0

        all_records = store.list_all(include_deleted=True)
        assert len(all_records) == 1
        assert all_records[0].deletion_tombstone is not None

        # Hard delete & scrub test
        res = store.hard_delete_and_scrub("mem-sql-1")
        assert res is True
        assert store.get("mem-sql-1") is None
        store.close()
    finally:
        if os.path.exists(db_path):
            os.remove(db_path)


def test_sqlite_audit_log_chain_and_tamper_detection():
    with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as f:
        db_path = f.name

    try:
        audit = SQLiteAuditLog(db_path)

        # Record events
        e1 = audit.record_event(actor="owner", event_type=AuditEventType.REVIEW_ACTION, payload={"ip": "127.0.0.1"})
        e2 = audit.record_event(actor="twin", event_type=AuditEventType.MEMORY_PROPOSED, payload={"mem_id": "m1"})
        e3 = audit.record_event(actor="owner", event_type=AuditEventType.MEMORY_APPROVED, payload={"mem_id": "m1"})

        assert e1.prev_hash == "0" * 64
        assert e2.prev_hash == e1.hash
        assert e3.prev_hash == e2.hash

        # Verify intact chain
        ok, msg = audit.verify_chain_integrity()
        assert ok is True
        assert "verified" in msg.lower()

        # Query events
        owner_events = audit.list_events(actor="owner")
        assert len(owner_events) == 2

        # Intentionally tamper with a record in SQLite
        audit.conn.execute("UPDATE audit_events SET event_json = json_set(event_json, '$.actor', 'malicious_actor') WHERE seq = 2;")
        audit.conn.commit()

        tampered_ok, tampered_msg = audit.verify_chain_integrity()
        assert tampered_ok is False
        assert "tamper detected" in tampered_msg.lower()

        audit.close()
    finally:
        if os.path.exists(db_path):
            os.remove(db_path)


def test_encrypted_snapshot_export_import():
    mem = MemoryRecord(
        id="mem-enc-1",
        subject="Favorite Coffee",
        value="Espresso",
        context="Daily routine",
        source_type="user_statement",
        source_ref="settings",
        observed_or_inferred=ObservedOrInferred.OBSERVED,
        profile_scope=ProfileScope.TWIN,
        sensitivity=Sensitivity.INTERNAL,
        consent_scope="owner",
        confidence=1.0,
    )

    audit = SQLiteAuditLog(":memory:")
    evt = audit.record_event("user", AuditEventType.MEMORY_APPROVED, {"id": "mem-enc-1"})

    passphrase = "UltraSecurePassphrase2026!"

    # Export
    envelope = SnapshotManager.export_encrypted_snapshot(
        memories=[mem],
        audit_events=[evt],
        passphrase=passphrase,
    )

    assert envelope.salt_b64 is not None
    assert envelope.ciphertext_b64 is not None

    # Import with correct passphrase
    imported_mems, imported_evts = SnapshotManager.import_encrypted_snapshot(envelope, passphrase)
    assert len(imported_mems) == 1
    assert imported_mems[0].subject == "Favorite Coffee"
    assert len(imported_evts) == 1
    assert imported_evts[0].event_type == AuditEventType.MEMORY_APPROVED

    # Import with incorrect passphrase -> fails authentication
    with pytest.raises(ValueError, match="AUTHENTICATION FAILURE"):
        SnapshotManager.import_encrypted_snapshot(envelope, "WrongPassphrase123")
