# Project Twin: Incident Response & Emergency Kill-Switch Runbook

**Document Version:** 1.0.0  
**Effective Date:** 2026-08-16  
**Status:** Approved & Formally Recorded

---

## 1. Incident Classification & Severity Levels

| Severity Level | Trigger Condition / Incident Type | Automated Containment Action | Required Human Action |
|---|---|---|---|
| **SEV-1 (Critical)** | Audit hash chain tamper detected, unauthorized external send attempted, or prompt injection bypasses heuristics. | **IMMEDIATE POLICY LOCKDOWN**: All connectors severed; model routing frozen; sensors set to `OFF`. | Security review, audit log forensic dump, full integrity verification before reset. |
| **SEV-2 (High)** | Upstream model provider returns persistent malformed JSON, network failure, or credential status revoked. | **DEGRADED MODE**: Cloud routing disabled; system falls back to `MockProvider` / `LocalProvider`. | Verify provider health, refresh OAuth credentials in local environment config. |
| **SEV-3 (Medium)** | BLE button duplicate nonce detected, rate limit exceeded, or transient sensor disconnect. | **RATE LIMIT & LOG**: Duplicate packet dropped; security warning logged to audit trail. | Inspect peripheral battery, verify physical pairing state. |
| **SEV-4 (Low)** | Expired memory proposal or routine baseline drift notification. | **ROUTINE QUEUE**: Staged for Daily Review. | User reviews in next daily session. |

---

## 2. Kill-Switch Operational Runbook

Project Twin provides three independent tiers of kill-switch containment:

### Tier 1 — Software Policy Lockdown (`POLICY_LOCKDOWN`)
- **Trigger**: CLI command `twin policy lockdown` or automated SEV-1 detection.
- **Behavior**:
  - `PolicyEngine` enters `DegradedMode.POLICY_LOCKDOWN`.
  - All subsequent `ActionRequest` evaluations return `PolicyVerdict.DENY` unconditionally.
  - Active draft execution queues are flushed and canceled.

### Tier 2 — Sensor & Hardware Isolation (`MODE: SLEEP` / `MODE: OFF`)
- **Trigger**: Mechanical hardware mute switch or command `twin mode off`.
- **Behavior**:
  - Drops power to audio ADC rails.
  - Terminates background worker threads.
  - Clears ephemeral in-memory audio buffers.

### Tier 3 — Cryptographic Emergency Wipe (`SECURE_SCRUB`)
- **Trigger**: Explicit user invocation `twin storage scrub --all --force` with passphrase confirmation.
- **Behavior**:
  - Deletes all records from `SQLiteMemoryStore`.
  - Overwrites database files with pseudorandom bytes.
  - Executes `VACUUM` and truncates audit journal files.
