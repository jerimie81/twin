# Project Twin: Comprehensive Data-Flow Map & Classification Matrix

**Document Version:** 1.0.0  
**Effective Date:** 2026-08-16  
**Status:** Approved & Formally Recorded

---

## 1. End-to-End Data Flow Architecture

The data lifecycle within Project Twin enforces strict local boundary containment, data minimization, and cryptographically verifiable logging.

```
[Raw User Input / Sensors] ───> [Perception & Ingestion Filter]
                                        │
                                        ▼ (Classification: LOCAL_ONLY / REDACTABLE / CLOUD_ALLOWED)
                                [Data Routing Engine]
                                        │
             ┌──────────────────────────┼──────────────────────────┐
             ▼                          ▼                          ▼
    [Local SQLite Memory]       [Inference Provider]      [Assistant Drafting]
    (Encrypted at Rest)         (Mock / Local / Cloud)    (Resolution & Preview)
             │                          │                          │
             ▼                          ▼                          ▼
     [BM25 Local Index]          [Model Response]         [Interactive Approval]
             │                          │                          │
             └──────────────────────────┼──────────────────────────┘
                                        ▼
                             [Policy Engine & Gates]
                                        │
             ┌──────────────────────────┴──────────────────────────┐
             ▼                                                     ▼
 [Append-Only Audit Log]                               [Sandboxed Connectors]
 (SHA-256 Hash Chained)                                (Simulated Receipt Gen)
```

---

## 2. Stage-by-Stage Data Path Specifications

### 2.1 Ingestion & Input Pipeline
- **Input Channels**: CLI text prompts, local microphone STT streams, BLE button events, ambient property sensor alerts.
- **Classification Engine**: Every incoming payload is tagged with a `DataClass`:
  - `LOCAL_ONLY`: Raw private thoughts, biometric data, credentials, location coordinates. Never leaves local boundary.
  - `REDACTABLE`: Text containing general queries with redactable PII (emails, phone numbers, names). Sanitized via regex/NER before permitted egress.
  - `CLOUD_ALLOWED`: Generic public domain knowledge requests explicitly authorized by user settings.

### 2.2 Storage & Memory Lifecycle
- **Durable Store**: `SQLiteMemoryStore` using Write-Ahead Logging (WAL) and local filesystem permissions (`0600`).
- **Memory Lifecycle**:
  - `PROPOSED`: Staged during conversation; visible only in `DailyReviewSession`.
  - `APPROVED`: User explicitly commits record to active durable memory.
  - `CORRECTED`: User edits value; historical entries preserved in `correction_history`.
  - `REJECTED`: Proposal discarded without entering durable retrieval.
  - `DELETED / TOMBSTONED`: Marked with timestamp; excluded from retrieval.
  - `SCRUBBED`: Database `VACUUM` run to overwrite free pages on disk.

### 2.3 Retrieval & Profile Partitioning
- **Twin Scope**: Full access to approved personal memories (`ProfileScope.TWIN`).
- **Assistant Scope**: Access strictly limited to task-specific, non-confidential items (`ProfileScope.ASSISTANT` or `ProfileScope.SHARED`).
- **Semantic Index**: `LocalMemoryIndex` computes BM25 token frequencies locally in memory. Zero vector embeddings or text snippets egress to third-party embedding APIs.

### 2.4 Model Provider Routing
- **Local Routing**: Standard route targets `LocalProvider` (Ollama/Llama.cpp on `127.0.0.1`) or deterministic `MockProvider`.
- **Cloud Route (Optional)**: Allowed only if `cloud_routing_enabled = True` AND input data is classified `CLOUD_ALLOWED` or successfully redacted.
- **Fail-Closed Gate**: If provider fails, network drops, or policy lockdown is engaged, all model invocations fail closed with structured `ProviderFailure`.

### 2.5 Assistant Drafting & Connector Sandbox
- **Draft Generation**: Content evaluated against prompt injection heuristics (`PROMPT_INJECTION_PATTERNS`).
- **Mandatory Disclosure**: Outbound content prepended with `[AI Assistant: Sent on behalf of the user]`.
- **Simulated Execution**: Connectors enforce test account boundaries (`*@example.com`, `+1555*`). No socket connections to live SMTP/IMAP/CalDAV servers exist in prototype.
- **Receipt Proof**: Every execution generates an immutable `ConnectorReceipt` stored with idempotency key.

### 2.6 Append-Only Audit Logging
- **Chained Integrity**: `SQLiteAuditLog` hashes `prev_hash + event_id + timestamp + actor + action + payload_json` with SHA-256.
- **Chain Verification**: Continuous sequential verification detects single-byte disk corruption or malicious SQL modifications.

### 2.7 Export, Backup, and Migration Path
- **Encrypted Envelope**: `SnapshotManager` packages all active records and audit events into a single JSON structure, derives 64-byte master keys via PBKDF2-HMAC-SHA256 (100,000 rounds), and outputs authenticated ciphertext with HMAC-SHA256 (`.twinpkg.enc`).
- **Restoration**: Decrypts and authenticates package with passphrase; rejects tampered payloads with `AUTHENTICATION FAILURE`.

### 2.8 Deletion & Zero-Residue Scrub Path
- **Soft Deletion**: Immediate removal from active queries via tombstone timestamps.
- **Hard Purge**: `DELETE FROM memory_records WHERE id = ?` followed immediately by SQLite `VACUUM` and memory cache clearing to guarantee zero recoverable forensic residue.
