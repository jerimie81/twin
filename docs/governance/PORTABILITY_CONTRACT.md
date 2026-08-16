# Project Twin: Encrypted Portability & Device Migration Contract

**Document Version:** 1.0.0  
**Effective Date:** 2026-08-16  
**Status:** Approved & Formally Recorded

---

## 1. Portability Format Specification (`.twinpkg.enc`)

To protect user sovereignty and prevent vendor lock-in, Project Twin defines an open, authenticated, and encrypted packaging standard for migrating memories, audit histories, and profile configurations across devices.

### 1.1 Envelope Structure

```json
{
  "salt_b64": "<16-byte random salt, Base64>",
  "iv_b64": "<16-byte random IV/nonce, Base64>",
  "ciphertext_b64": "<Encrypted SnapshotPackage payload, Base64>",
  "hmac_signature_b64": "<HMAC-SHA256 signature over salt + iv + ciphertext, Base64>"
}
```

### 1.2 Cryptographic Key Derivation
- **Key Derivation Function**: PBKDF2 with HMAC-SHA256.
- **Iterations**: 100,000 rounds.
- **Derived Output Length**: 64 bytes (32 bytes `encryption_key`, 32 bytes `authentication_key`).
- **Passphrase Requirement**: Minimum 16 characters or 128-bit master recovery key.

---

## 2. Inner Payload Schema (`SnapshotPackage`)

The decrypted payload contains the complete state necessary to reconstitute Twin without losing provenance:

```json
{
  "version": "1.0.0",
  "created_at_utc": "2026-08-16T00:00:00Z",
  "system_metadata": {
    "source_platform": "Linux x86_64",
    "twin_core_version": "0.1.0"
  },
  "memories": [
    {
      "id": "mem-001",
      "subject": "User dietary preferences",
      "value": "Oat milk only",
      "context": "Coffee conversation",
      "source_type": "conversation",
      "observed_or_inferred": "observed",
      "profile_scope": "twin",
      "sensitivity": "internal",
      "consent_scope": "owner",
      "confidence": 0.98,
      "created_at": "2026-08-16T00:00:00Z",
      "status": "approved",
      "correction_history": [],
      "model_version": "twin-0.1.0",
      "deletion_tombstone": null
    }
  ],
  "audit_events": [
    {
      "id": "evt-001",
      "timestamp": "2026-08-16T00:00:00Z",
      "event_type": "memory_approved",
      "actor": "owner",
      "prev_hash": "0000000000000000000000000000000000000000000000000000000000000000",
      "hash": "8f4b23c9e..."
    }
  ]
}
```

---

## 3. Migration & Verification Workflow

1. **Export Phase**:
   - Operating state switches to `MIGRATION`.
   - `SQLiteMemoryStore` and `SQLiteAuditLog` take atomic snapshots.
   - `SnapshotManager.export_encrypted_snapshot()` derives keys, encrypts payload, and verifies HMAC signature.
   - File written to destination archive (e.g. `twin_backup_20260816.twinpkg.enc`).
2. **Import Phase**:
   - Destination device boots into clean initialization mode.
   - User inputs migration passphrase.
   - `SnapshotManager.import_encrypted_snapshot()` computes HMAC; if mismatch, import terminates with `AUTHENTICATION FAILURE`.
   - Records and audit chains are populated into local SQLite stores.
   - Destination runs `SQLiteAuditLog.verify_chain_integrity()` to guarantee complete mathematical consistency from genesis.
3. **Source Deletion Verification**:
   - Once the destination device confirms intact chain verification, the source device executes secure wipe (`hard_delete_and_scrub` + disk overwrite).
