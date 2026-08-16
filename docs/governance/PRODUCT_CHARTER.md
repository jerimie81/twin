# Project Twin: Product Charter & Core Governance Manifest

**Document Version:** 1.0.0  
**Effective Date:** 2026-08-16  
**Status:** Approved & Formally Recorded  
**Scope:** Foundational product definitions, non-goals, user roles, initial workflow, and design decisions.

---

## 1. Selected Initial Workflow

For the first working prototype, Project Twin specifies exactly one initial low-consequence workflow:

> **Selected Workflow:** Summarize user-approved incoming messages and stage drafted responses with mandatory AI disclosure and explicit interactive approval before execution.

- **Preconditions:** Message connector configured with test/sandboxed accounts; operating mode is `ACTIVE`; policy engine is in `NORMAL` mode.
- **Workflow Steps:**
  1. Receive incoming message via sandboxed connector.
  2. Parse recipient, subject, body, timestamps, and quotes via `ResolutionEngine`.
  3. Evaluate data classification (`LOCAL_ONLY`, `REDACTABLE`, `CLOUD_ALLOWED`).
  4. Generate response draft with mandatory `[AI Assistant: Sent on behalf of the user]` banner.
  5. Stage draft into `DraftingEngine` with `PROPOSED` status and unique idempotency key.
  6. Present draft preview to owner.
  7. Await explicit human interactive approval (`approve_draft`).
  8. Execute simulated send through `FakeMessageConnector` and record immutable `ConnectorReceipt` in audit log.

---

## 2. Selected Platforms & Research Launch Jurisdiction

### 2.1 Primary Device & OS Platform
- **Primary Host Platform:** Linux (x86_64 / ARM64, kernel 6.x+) running local control plane with Python 3.11+ / Rust / SQLite.
- **Client Endpoints:** Terminal CLI / Rich TUI, local web control dashboard (`127.0.0.1`), and Android client companion (minSdk 29, Android 10+).

### 2.2 Initial Research Launch Jurisdiction
- **Research Benchmark Jurisdiction:** United States — California (CCPA / CPRA / CalOPPA baseline).
- **Key Legal Invariants:** Explicit opt-in consent for sensitive data; mandatory automated bot disclosure (B. & P. Code § 17941); right to deletion with zero residual artifacts; right to portable data export.

---

## 3. The Six Resolved Design Decisions

1. **Single-User First**:
   - The initial system supports exactly one owner account (`user_id`). Multi-user, multi-Twin, and household cohabitation behaviors are deferred and require separate consent, storage namespaces, and cryptographic keys.
2. **Portable Persistence & Operating Modes**:
   - The local control plane is the sole source of truth. System states (`ACTIVE`, `SLEEP`, `OFF`, `MIGRATION`) define sensor, queue, network, and provider boundaries.
3. **Personality & Memory Ownership**:
   - The user exclusively owns all personality parameters, raw memories, embeddings, audio captures, and derived summaries. No third-party model provider may train on Twin data.
4. **Permanent Prohibited Behaviors**:
   - Zero hidden recording, zero undisclosed voice impersonation, zero medical diagnosis/treatment claims, zero autonomous 911/PSAP dispatch, and zero physical lock actuation.
5. **Relationship & Role Boundaries**:
   - Twin is an AI companion and productivity tool; it must never claim human consciousness, exclusive emotional loyalty, or substitute for professional medical/legal care.
6. **Voice Cloning & External Communication Policy**:
   - External communication uses synthetic Assistant voice with clear AI disclosure. Voice cloning is restricted to local owner interactions or explicitly consented outbound drafts.

---

## 4. User Roles & Least-Privilege Hierarchy

| Role | Scope | Permitted Actions | Prohibited Actions |
|---|---|---|---|
| **Owner / Resident** | Primary user | Daily review, approve drafts, edit/delete memory, toggle mode, run drills, configure privacy zones. | Bypass audit logs, disable mandatory disclosure to external parties. |
| **Family Caregiver** | Read-only care monitor | View system status, receive calibrated routine deviation notifications. | Access private Twin memories, approve external message drafts, modify network settings. |
| **Clinician** | Supervised observer | View health/routine trends with uncertainty metrics, acknowledge notifications. | Autonomous medical diagnosis, direct device control. |
| **Device Administrator** | Hardware/IT maintenance | Configure network, inspect audit hash chains, execute software updates, trigger secure wipe. | Read decrypted user conversation memories. |
| **External Recipient** | Third party | Receive AI-disclosed drafts sent after explicit human approval. | Query internal memory store or inspect system state. |

---

## 5. Non-Goals & Out-of-Scope Capabilities

- **No Live Emergency Services (E911/PSAP) Integration**: Prototype strictly uses simulated test drills in certified environments.
- **No Physical Actuation**: No smart lock opening/closing, security disarming, or high-voltage appliance switching.
- **No Biometric Surveillance**: No facial recognition, emotion tracking, or ambient bystander eavesdropping.
- **No Unattended Sending**: No autonomous email/message dispatch without user preview.
