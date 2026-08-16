# Project Twin: Retention, Expiry, and Forensic Deletion Policy

**Document Version:** 1.0.0  
**Effective Date:** 2026-08-16  
**Status:** Approved & Formally Recorded

---

## 1. Retention Schedule by Data Category

Every data artifact in Project Twin is subject to an explicit Time-To-Live (TTL), periodic review cycle, and deterministic destruction protocol.

| Data Category | Default Retention Period | Storage Location | Automatic Expiry Behavior | Destruction Protocol |
|---|---|---|---|---|
| **Raw Audio Streams** | 0 seconds (Volatile RAM only) | RAM ring buffer | Discarded after wake-word / STT chunking (max 5s). | Zeroed in volatile memory. |
| **STT Transcripts (Unprocessed)** | 24 hours | RAM / ephemeral SQLite table | Auto-purged after daily review session. | Hard delete + page scrub. |
| **Proposed Memories** | 7 days | `SQLiteMemoryStore` (`PROPOSED`) | Expired if not reviewed within 7 days. | Soft tombstone then hard purge. |
| **Approved Durable Memories** | Indefinite (or user-configured TTL) | `SQLiteMemoryStore` (`APPROVED`) | Expiry evaluated on retrieval against `expires_at`. | Tombstone + `VACUUM` scrub. |
| **BM25 In-Memory Index** | Ephemeral / Daemon runtime | RAM (`LocalMemoryIndex`) | Rebuilt on startup from active non-tombstoned records. | Cleared on process exit. |
| **Audit Log Events** | 365 days (rolling) | `SQLiteAuditLog` | Retained for tamper-verification chain. | Archival to encrypted cold storage. |
| **Simulated Connector Receipts** | 90 days | `ConnectorRegistry` / SQLite | Expired after 90 days. | Deleted with audit record reference. |
| **Routine Deviation Observations** | 30 days (rolling) | `RoutineBaselineTracker` | FIFO rolling window for baseline statistics. | Overwritten as new observations arrive. |
| **Encrypted Snapshot Backups** | User-controlled | `.twinpkg.enc` files | User-managed archival. | Overwrite with random bytes prior to unlink. |
| **Provider Ephemeral Cache** | 0 seconds | Model provider plane | Local provider configured with zero disk caching. | Verified no upstream cloud retention. |

---

## 2. Forensic Zero-Residue Deletion Protocol

To satisfy CCPA, GDPR Article 17 ("Right to Erasure"), and strict privacy guarantees, deleting a memory must prevent forensic recovery from database unallocated pages or system journals.

### 2.1 Two-Stage Erasure Process
1. **Stage 1 — Tombstone**:
   - The record is marked with a UTC deletion timestamp (`deletion_tombstone = utcnow()`) and status `DELETED`.
   - All retrieval queries immediately filter out the record.
2. **Stage 2 — Hard Purge & Disk Scrubbing**:
   - Executed via `SQLiteMemoryStore.hard_delete_and_scrub(record_id)`:
     ```sql
     DELETE FROM memory_records WHERE id = ?;
     VACUUM;
     ```
   - `VACUUM` rebuilds the entire database file, releasing and zeroing unused database pages back to the operating system, eliminating residual strings in file slack space.

### 2.2 Provider Zero-Retention Guarantee
- The `LocalProvider` interacts with local Ollama/Llama.cpp instances running with logging disabled (`OLLAMA_NOPRUNE=false`, `OLLAMA_ORIGINS=""`).
- For any policy-approved cloud routing, only stateless API endpoints with zero-data-retention enterprise agreements are authorized.
