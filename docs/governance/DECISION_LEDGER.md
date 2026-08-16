# Project Twin: Architecture Decision Ledger & Evidence Register

**Document Version:** 1.0.0  
**Effective Date:** 2026-08-16  
**Status:** Approved & Formally Recorded

---

## 1. Evidence Classification Hierarchy

Every architectural claim and benchmark finding in Project Twin is classified into one of four evidence tiers:

- **TIER 1 (Empirical Evidence)**: Backed by runnable automated test suites, benchmarks with explicit denominators, or physical hardware measurements.
- **TIER 2 (Formal Specification)**: Documented architectural contracts, Pydantic schemas, or legal/governance manifests.
- **TIER 3 (Design Hypothesis)**: Proposed architectural pattern or user-experience model awaiting empirical validation.
- **TIER 4 (Research Speculation)**: Long-term conceptual idea (e.g. multi-user household Twin mesh) not authorized for implementation.

---

## 2. Formal Decision Ledger

| Decision ID | Decision Title | Evidence Tier | Status | Rationale & Trade-off Analysis |
|---|---|---|---|---|
| **ADR-001** | Single-User First Architecture | Tier 1 & 2 | **ACCEPTED** | Simplifies cryptographic key management, prevents accidental cross-user private memory leaks, and provides strict isolation before multi-user complexity. |
| **ADR-002** | Local SQLite Control Plane with WAL & Chained Hashes | Tier 1 | **ACCEPTED** | Guarantees data sovereignty, offline availability, zero cloud lock-in, and tamper-evident audit trails (`99/99 tests passed`). |
| **ADR-003** | Dual Profile Partitioning (Twin vs Assistant) | Tier 1 | **ACCEPTED** | Ensures personalized companion memory is strictly isolated from external professional communications. |
| **ADR-004** | Draft-First External Communication with Mandatory AI Disclosure | Tier 1 | **ACCEPTED** | Eliminates accidental or adversarial external message dispatches; guarantees compliance with bot disclosure regulations. |
| **ADR-005** | Standard Library HTTP Client for LocalProvider | Tier 1 | **ACCEPTED** | Avoids heavy asynchronous dependencies in the core package while providing full compatibility with Ollama / Llama.cpp REST endpoints. |
| **ADR-006** | Simulated Emergency Drill Pilot Boundary | Tier 1 & 2 | **ACCEPTED** | Prohibits live E911/PSAP connections in the prototype while providing structured test envelopes (`HandoffEnvelope`) for certified test facility drills. |

---

## 3. Open Tracked Blockers & Future Gates

| Blocker ID | Associated Phase | Description | Required Gate to Unlock |
|---|---|---|---|
| **BLK-001** | Phase 3A (Assisted Living) | Physical hardware appliance casing and accessibility panel testing. | Hardware-in-the-loop acoustic and vision benchmark in consented living lab. |
| **BLK-002** | Phase 6 (Crash Safety) | Multi-stakeholder signoff from independent carrier, PSAP authority, and legal counsel. | Written operational, legal, and safety engineering signoffs (`SafetyCaseSignoffs.is_fully_authorized() == True`). |
| **BLK-003** | Phase 7 (Emergency Pilot) | Live network drill authorization. | Formally approved emergency communications district drill permit; live network execution remains locked in software. |
