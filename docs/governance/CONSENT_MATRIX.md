# Project Twin: Multi-Stakeholder Consent Matrix

**Document Version:** 1.0.0  
**Effective Date:** 2026-08-16  
**Status:** Approved & Formally Recorded

---

## 1. Stakeholder Consent Taxonomy

Project Twin operates on an explicit, revocable, and granular consent framework across all human entities interacting with or impacted by the system.

| Stakeholder Category | Capture & Ingestion Policy | Data Access Scope | Retention & Storage Policy | Consent Mechanism | Revocation Rights |
|---|---|---|---|---|---|
| **Primary Owner** | Full opt-in capture during active modes; hardware switch mute overrides all capture. | Full access to Twin and Assistant memory scopes, audit log, and configuration. | Durable storage until explicitly deleted or expired via TTL. | Initial cryptographically signed setup manifest. | Immediate via CLI/TUI (`twin review --delete`, `twin memory scrub`). |
| **Household Member (Cohabitant)** | Prohibited by default. Passive overheard audio is discarded immediately; no profile inference without separate account setup. | No access to Owner private memory; isolated namespace if secondary account is created. | Zero retention of bystander audio or speech transcripts. | Explicit signed consent agreement per cohabitant. | Immediate; triggers purge of any accidentally associated records. |
| **Guest / Visitor** | Strictly prohibited. Wake-word detection runs on local edge; unauthenticated speech discarded in volatile memory. | Zero access. | Zero retention. | Physical privacy notice displayed at entrance; hardware mute switch activated. | Implicit right to non-recording; device placed in `SLEEP` or `OFF`. |
| **Domestic Worker / Contractor** | Strictly prohibited. Sensitive spaces (work zones, private rooms) default to non-capture. | Zero access. | Zero retention. | Written agreement; privacy zone exclusion configured in appliance RBAC. | Pre-configured privacy schedule or physical hardware cutoff. |
| **Minor / Child** | Prohibited under COPPA / UK Age Appropriate Design Code. Zero biometric or memory extraction. | Zero access. | Zero retention. | Parental consent gate (not authorized in prototype). | Permanent non-capture invariant. |
| **External Recipient** | Receives only user-reviewed and approved draft communications with mandatory AI disclosure. | Receives outbound message payload only; no memory access. | Recipient message logged in owner's local audit trail. | Implied receipt via standard messaging protocols; mandatory AI disclosure banner attached. | Recipient can request block/opt-out, recorded in connector blocklist. |
| **Family Caregiver** | Read-only access to aggregated routine deviation summaries and calibrated alerts. | Restricted to caregiver dashboard; zero access to private conversational memories. | Aggregate routine metrics stored with 30-day rolling TTL. | Bilateral consent between Resident and Caregiver with signed authorization. | Either Resident or Caregiver can revoke caregiver link immediately via RBAC. |
| **Clinician / Healthcare Provider** | Observational review of aggregated wellness metrics during approved clinical consultations. | Anonymized / minimized trend reports with uncertainty labels. | Exported reports subject to HIPAA / local health privacy rules. | Formal clinical consent agreement. | Revocable at any time by patient/resident. |
| **Device Administrator** | System telemetry (CPU, battery, network status, audit chain hashes). | Zero access to decrypted personal memory contents. | System logs retained for diagnostics (max 14 days). | Administrative credential provisioning. | Revocable by Owner via physical master key reset. |

---

## 2. Invariant Rules for Multi-User Cohabitation

1. **No Inferred Consent**: Living in the same household or speaking in the same room does not constitute consent for memory retention.
2. **Volatile Acoustic Scrubbing**: Audio frames that do not match the authorized owner wake-word or explicit voice phrase are purged from RAM within 200ms.
3. **Third-Party Bystander Protection**: If multiple voices are detected during conversation, the system flags the interaction as `AMBIGUOUS_MULTI_SPEAKER` and abstains from auto-proposing durable memories.
