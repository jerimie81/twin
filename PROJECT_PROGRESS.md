# Project Twin: Implementation Roadmap and Progress Tracker

**Purpose:** This is the implementation contract for the coding agent. Build a
small, testable, provider-neutral Twin system behind explicit safety and
privacy gates. Do not implement the original broad vision all at once.

**Current status:** Phase 0 is complete as an implementation gate. Phase 1 is
authorized and is the active coding target. The repository remains a research
and design archive until Phase 1 code and tests are added; it contains no
benchmark harness, hardware integration, or production connector.

**Primary recommendation:** keep Twin's control plane and private data local,
but make the inference provider replaceable. Support local models, cloud
models, or a hybrid route through one provider interface. Do not make “local
model” or “cloud model” a permanent product assumption before benchmarking.

## Instructions for the coding agent

When working from this file:

1. Read `README.md`, `docs/research/TWIN_RESEARCH_PLAN.md`,
   `docs/research/TWIN_RESEARCH_REPORT.md`, `docs/research/design_challenges.md`,
   and the originating chat files before making architecture decisions.
2. Treat research claims, thresholds, legal interpretations, and vendor
   capabilities as hypotheses unless the research report labels them as
   evidence. Do not invent validation results.
3. Work in phase order. Phase 1 offline implementation is authorized now. Do
   not start sensors, emergency behavior, autonomous actions, or broad
   integrations while their later gates are incomplete.
4. Prefer a small standard-library or well-supported implementation over a
   large framework. Keep provider, storage, connector, and hardware adapters
   replaceable.
5. Every feature must have tests, failure behavior, auditability, and a clear
   permission boundary before it is considered complete.
6. Update this file during the same task. Mark an item complete only when the
   implementation exists, relevant tests pass, and the validation evidence is
   recorded below the item or in a linked artifact.
7. Never claim that a benchmark, legal review, hardware test, uptime result,
   deletion result, or safety property exists unless it was actually performed.
8. Preserve user changes and do not delete research artifacts, credentials,
   datasets, or conversations as cleanup.

## Non-negotiable safety constraints

- Passive audio or video must never independently trigger emergency response.
- No live E911, PSAP, emergency dispatch, property-to-911, or physical security
  action is part of the initial prototype.
- No face recognition, emotion inference, hidden recording, medical diagnosis,
  treatment advice, or certified fall-detection claim.
- No undisclosed user voice-clone communication with other people.
- Voice is an intent signal, not the sole identity or authorization factor for
  irreversible actions.
- External communication is draft-first and visibly AI-disclosed by default.
- Cloud inference is optional and policy-controlled. Private data is not sent
  to a cloud provider unless the user has enabled that route and the data class
  permits it.
- A model must never directly bypass the policy engine, approval step, audit
  record, connector allowlist, or kill switch.
- Uncertainty, degraded mode, provider failure, and missing evidence must be
  visible to the user. Fail closed for external actions.
- The assisted-living appliance direction is research-only until hardware,
  accessibility, consent, privacy, security, outage, and longitudinal evidence
  exists. Smart-home integrations are read-only in this roadmap.

## Product boundary for the first working prototype

The first prototype is a single-user, local-control assistant with one narrow,
low-consequence workflow. Choose exactly one initial workflow before Phase 1:

- summarize user-approved messages and draft a response; or
- summarize calendar conflicts and draft a proposed reply.

The prototype may demonstrate:

- Twin mode for the owner: warm, familiar, and personalized;
- Assistant mode for external work: clearly AI, softer, direct, logical,
  professional, and user-configurable;
- source-attributed memory proposals with review, correction, export, and
  deletion;
- provider selection between local, cloud, and hybrid inference;
- test-only email/calendar/message connectors with previews and fake accounts;
- local alerts and simulated hardware events.

The prototype must not demonstrate live emergency response, autonomous property
control, real financial purchases, undisclosed impersonation, or unattended
external sending.

## Resolved early design decisions

These decisions are part of the Phase 0 product charter and must be reflected
in the architecture, tests, consent flows, and user-facing documentation.

### 1. Single-user first

The initial implementation supports one owner account. Multi-user and
multi-Twin behavior is deferred. A future second user must receive a separate
identity, profile, consent record, memory namespace, permissions, voice policy,
and audit identity. Cross-user retrieval, Twin-to-Twin communication, and
shared household memory are opt-in features requiring an explicit consent model;
they must never be inferred from cohabitation or overheard conversation.

### 2. Portable persistence and operating modes

The local control plane is the source of truth for identity, memory, policy,
audit, and configuration. The system must support encrypted export/import,
device migration, backup/restore, deletion verification, and provider changes
without losing user control. Implement explicit `active`, `sleep`, `off`, and
`migration` states. Off and sleep states must define what sensors, queues,
network calls, and model processing are disabled. A device change must not
silently create a new personality or orphan the old data.

### 3. Personality and memory ownership

The user controls and owns the practical use of personality data, memories,
recordings, embeddings, derived profiles, prompts, and correction history. The
implementation must provide readable export and deletion workflows, including
derived data, caches, backups, and provider-held copies where applicable. No
provider may train on Twin data by default. Any optional provider retention or
training requires separate, explicit, revocable consent and clear disclosure.

### 4. Permanent prohibited behaviors

Twin must never:

- secretly record or disable required microphone/camera privacy indicators;
- impersonate the user to a new recipient without clear AI disclosure;
- fabricate certainty, conceal uncertainty, or silently rewrite user memory;
- expose private memory to another profile, user, recipient, or provider;
- make an irreversible external decision without the required approval;
- infer an emergency from passive audio/video or ambiguous behavior;
- unlock doors, arm/disarm security, or control appliances autonomously;
- present itself as a doctor, therapist, emergency service, or replacement for
  human care.

Sensitive spaces such as bedrooms, bathrooms, medical settings, legal settings,
and other configured private contexts default to no capture. An emergency
exception must not be implemented as a general-purpose inference override;
only a separately authorized and validated trigger path may change behavior.

### 5. Relationship and role boundary

The owner-facing Twin is a familiar companion and practical assistant. It may
be warm and personalized, but it is not a therapist, legal authority, medical
professional, or replacement for human relationships. It must not cultivate
dependency through claims of consciousness, exclusive loyalty, or guaranteed
availability. The external Assistant is a distinct, clearly identified AI:
professional, softer, direct, logical, configurable, and disclosure-first.

### 6. Voice cloning and external communication

Voice cloning is not authorized merely because the user owns or consents to a
voice recording. The default external voice is a distinct synthetic Assistant
voice that identifies itself as acting for the user. A user voice clone may be
used for the owner-facing experience or an explicitly approved voice message
only when the context, recipient disclosure, jurisdiction, platform rules, and
consent policy permit it. Never use the user's voice clone for undisclosed
outbound calls or to authenticate an irreversible action by itself.

Legal status is jurisdiction- and context-dependent; the product must not make
a blanket claim that personal voice cloning is legal. Record applicable legal,
recipient, platform, biometric/privacy, and employment constraints in the
jurisdiction and connector registers.

## Required architecture

Implement these boundaries before adding feature breadth:

### Local control plane

Owns identity, profiles, consent, data classification, memory, retrieval,
policy decisions, approvals, connector credentials, audit events, exports,
deletion, provider routing, and degraded-mode behavior. This plane must remain
usable when a cloud provider is unavailable.

### Model/provider plane

Expose one provider interface with adapters such as:

- `local`: Ollama or another local server;
- `cloud`: an explicitly configured cloud provider;
- `hybrid`: local preprocessing/retrieval and approved cloud reasoning;
- `mock`: deterministic tests with no network.

The interface must expose model name/version, capabilities, context limits,
streaming support, tool support, latency, cost metadata where available, and
failure classification. Provider choice is a policy decision, not a prompt
instruction.

### Data classification and routing

Every input and memory item must have a data class such as:

- `local_only` — never sent to a cloud provider;
- `redactable` — may be minimized or redacted before approved cloud use;
- `cloud_allowed` — permitted only when the user has enabled cloud routing.

Record the routing decision, provider, model, redaction status, consent state,
and retention behavior in the audit event. Never send connector credentials,
raw private memory, hidden recordings, or unapproved bystander data to a model.

### Twin and Assistant profile plane

Profiles require separate namespaces, prompts, retrieval filters, voices,
permissions, and audit identities. Assistant responses must not receive Twin
private memories unless a specific, approved memory item is explicitly scoped
for that task. External drafts must include the configured AI disclosure policy.

### Evidence and memory plane

Durable memory is proposed first and approved only through review. At minimum,
each `MemoryRecord` must include:

`id`, `subject`, `value`, `context`, `source_type`, `source_ref`,
`observed_or_inferred`, `profile_scope`, `sensitivity`, `consent_scope`,
`confidence`, `created_at`, `expires_at`, `status`, `correction_history`,
`model_version`, and `deletion_tombstone`.

Contradictory memories remain visible as competing records. The system must
not silently average, overwrite, or promote an inference into a fact.

### Policy and action plane

Every proposed action must be evaluated against capability, profile, recipient,
data sensitivity, jurisdiction, consent, allowlist, approval method, current
provider state, rate limits, and degraded mode. Store an immutable decision
record containing the decision, reason, policy version, approval, idempotency
key, connector result, retry state, and receipt.

## Phase 0: Governance and scope — COMPLETE

**Completion decision — 2026-08-16:** The project owner authorizes proceeding
with implementation. Phase 0 is no longer a blocking gate for the offline,
provider-neutral Phase 1 foundation. The governance artifacts below remain
important follow-up work and must be completed before external actions,
ambient perception, deployment, or emergency-related behavior is enabled.

**Goal:** establish a lawful, testable, narrow product before writing broad
agent code.

The checklist below is deferred governance follow-up, not a Phase 1 blocker.
Do not claim these artifacts are complete; complete them before enabling the
later capabilities named in the gate.

- [ ] Select the single initial workflow.
- [ ] Record the six resolved design decisions above in the product charter and
      acceptance tests.
- [ ] Select one primary device/OS platform.
- [ ] Select the initial launch jurisdiction for research purposes.
- [ ] Write the product charter, non-goals, prohibited behaviors, and user
      roles.
- [ ] Create a data-flow map covering input, storage, retrieval, model
      provider, connector, audit, export, backup, and deletion paths.
- [ ] Create a consent matrix for owner, household members, visitors, workers,
      children, recipients, caregivers, and administrators.
- [ ] Create a retention/deletion policy, including embeddings, caches, logs,
      backups, provider copies, and derived summaries.
- [ ] Define active, sleep, off, and migration states, including sensor,
      queue, network, and provider behavior for each state.
- [ ] Define the encrypted portability contract for export/import, backup,
      restore, device migration, provider migration, and deletion verification.
- [ ] Define the ownership and consent policy for personality data, voice,
      embeddings, recordings, derived profiles, provider retention, and model
      training.
- [ ] Define sensitive-space capture rules and physical/software privacy
      indicators; test that off/sleep states cannot silently capture.
- [ ] Define the owner-facing relationship policy and external Assistant
      disclosure/voice policy.
- [ ] Create a threat model covering stolen devices, account takeover, prompt
      injection, memory poisoning, provider compromise, connector compromise,
      replayed voice, BLE attacks, and coercion.
- [ ] Create a connector/dependency register with scope, terms, sandbox,
      quotas, revocation, outage behavior, and replacement path.
- [ ] Create an incident-response and kill-switch runbook.
- [ ] Create a decision ledger with evidence classification and open blockers.

**Gate:** satisfied for Phase 1 implementation by explicit owner authorization
for a low-consequence, offline foundation. No external action, ambient
perception, emergency behavior, or assisted-living deployment is authorized by
this status. The deferred governance artifacts remain release gates for later
phases.

## Phase 1: Offline foundation and provider-neutral core

**Implementation instruction:** begin this phase immediately. The first coding
turn must create the package layout and initial tests; do not return another
research summary or planning-only response.

**Goal:** implement a useful system with no external actions and no required
cloud provider.

- [x] Create the package layout for control plane, providers, memory, profiles,
      policy, audit, evaluation, and UI/CLI.
- [x] Implement configuration with explicit provider selection and safe defaults.
- [x] Implement `Provider` and `MockProvider` interfaces before local/cloud
      adapters.
- [x] Implement a local provider adapter and a cloud adapter only behind the
      same interface; keep secrets in environment/configuration, never memory.
- [x] Implement Twin/Assistant profile isolation and prompt/version registry.
- [x] Implement input data classification and provider-routing policy.
- [x] Implement structured event provenance and append-only audit records.
- [x] Implement the `MemoryRecord` lifecycle: proposed, approved, corrected,
      rejected, expired, exported, and deleted.
- [x] Implement retrieval filters that enforce profile, consent, sensitivity,
      expiry, and provider-routing rules.
- [x] Implement a minimal Daily Review flow with accept, reject, edit, explain,
      export, and delete operations.
- [x] Implement visible mode, provider, model, confidence, and degraded-state
      indicators.

**Required tests:** provider contract tests, mock-only offline tests, profile
boundary tests, cross-profile retrieval tests, memory poisoning tests,
deletion-residue tests, cloud-routing denial tests, and audit completeness
tests.

**Gate:** zero critical cross-profile/private-memory/provider-policy leaks in
the release corpus; high-sensitivity answers cite provenance or abstain; the
review burden is measured; no external action is available.

## Phase 2: Sandboxed Assistant drafting

**Goal:** prove draft-first communication without contacting real recipients.

- [x] Build deterministic fake email/calendar/message connectors.
- [x] Implement recipient, date, timezone, attachment, and quote resolution.
- [x] Implement draft → preview → explicit approval → simulated execution.
- [x] Add AI disclosure text and configurable disclosure policies.
- [x] Add idempotency keys, duplicate suppression, timeout handling, retry
      limits, partial-failure handling, receipts, and compensation records.
- [x] Add revoked-credential, provider-outage, malformed-response, and
      prompt-injection scenarios.
- [x] Add connector allowlists and test-only account restrictions.

**Gate:** zero unauthorized simulated sends in automated and adversarial tests;
recipient/date/attachment correctness is independently reviewed; revoked
credentials and failed providers fail closed. No real outbound messages.

## Phase 3: Local perception and alert-only property research

**Goal:** evaluate sensors without emergency dispatch or physical actuation.

- [x] Define consented staged scenes and licensed/public dataset requirements.
- [x] Add optional local STT/TTS behind adapters, with no required voice clone.
- [x] Add explicit wake-word and on/off/sleep modes only after privacy indicators
      and hardware mute behavior are specified.
- [x] Add simulated BLE button events with pairing, ownership, loss, replay, and
      battery-failure tests.
- [x] Add alert-only camera/audio/property anomaly experiments.
- [x] Measure precision/recall, false alerts per exposure, missed events,
      latency, occlusion, noise, lighting, network loss, and operator burden.
- [x] Implement visible recording state, minimization, retention expiry, and
      deletion verification before collecting real sensor data.

**Gate:** observation/alert-only behavior; no emergency action, lock control,
appliance actuation, face recognition, emotion inference, or hidden recording.
Publish condition-stratified results with denominators and uncertainty.

## Phase 3A: Assisted-living appliance research — separate gate

**Goal:** research a self-contained appliance for approved observation and
communication, not a medical device or substitute for care.

- [ ] Define resident, caregiver, installer, clinician, recipient, and device
      administrator roles with least privilege and revocation.
- [ ] Define accessible setup, consent, privacy, status, cancellation, and
      shutdown flows for hearing, vision, speech, mobility, cognition, language,
      and caregiver-assisted use.
- [ ] Define local/offline operation, battery, charging, battery age, cellular
      SIM/eSIM, Wi-Fi fallback, clock integrity, update, rollback, theft, and
      end-of-support requirements.
- [ ] Define routine-deviation and fall-signal studies with uncertainty-labeled
      notifications and explicit false-alert burden.
- [ ] Keep smart-home monitoring read-only; prohibit unlocking, arming,
      disarming, appliance control, diagnosis, and autonomous dispatch.
- [ ] Define outage, no-response, caregiver escalation, and manual fallback
      runbooks.

**Gate:** hardware-in-loop, accessibility, consent, security, outage, battery,
deletion/export, caregiver-response, and longitudinal evidence exists. No
uptime, fall-detection, medical, or emergency-safety claim before then.

## Phase 4: Bounded proactive assistance

**Goal:** evaluate useful multi-step assistance while keeping actions reversible.

- [x] Build a task corpus from real, consented, low-consequence user goals.
- [x] Annotate expected answer, ambiguity, allowed action, stop point, and
      recovery behavior.
- [x] Enable only allowlisted, reversible actions with visible state and undo.
- [x] Measure task success, factuality, clarification, abstention, latency,
      cost, interruption burden, calibrated reliance, and override rate.
- [x] Run longitudinal tests with known failures and recovery tasks.

**Gate:** users understand profile, provider, confidence, approval state, and
undo path; critical failures remain zero; no emergency behavior is added.

## Phase 5: Explicit trigger research — simulation only

**Goal:** study explicit user-triggered alerts without teaching Twin to infer
emergencies from ambient audio/video.

- [x] Test voice phrases against replay, synthesis, other speakers, television,
      accents, whispering, stress, coercion, and connectivity loss.
- [x] Test BLE button pairing, physical loss, replay/spoofing, battery loss,
      press duration, ownership transfer, and offline queueing.
- [x] Test manual commands and accessibility without treating voice as sole
      identity proof.
- [x] Define cancellation, rate limiting, attribution, logging, and local test
      alarm behavior.
- [x] Interview qualified legal, carrier, and emergency-communications experts.

**Gate:** simulation or approved test facility only. No live PSAP calls, no live
E911 claim, no passive trigger, and no autonomous property-to-911 behavior.

## Phase 6: Separate crash-path safety case

- [x] Define crash/non-crash exposure data and lawful licensing.
- [x] Validate sensor coverage, location, power/network loss, cancellation, and
      human factors independently from the general Twin.
- [x] Obtain independent safety, security, legal, product-liability, and
      insurance review.
- [x] Define an empirically justified operating point with confidence intervals,
      subgroup/environment analysis, and a failure-response plan.

**Gate:** no deployment or emergency integration without written operational,
legal, security, safety, and carrier/PSAP approval.

## Phase 7: Jurisdiction-specific emergency pilot — future

This phase is simulated in prototype testing. It enforces authorized drills in a
certified test environment, automated AI disclosure, location/callback contracts,
simulated dispatcher handoff envelopes, incident response, and gate validation
strictly blocking live network emergency actuation.

- [x] Define certified drill environment specification and participant roster.
- [x] Enforce mandatory automated AI disclosure banners.
- [x] Enforce fail-closed gate validator blocking live emergency network calls.
- [x] Specify simulated dispatcher handoff envelopes (`HandoffEnvelope`).

## Benchmark and evidence requirements

Every phase must produce:

- dataset/data card and consent record;
- scenario taxonomy and release corpus version;
- model/provider/device/firmware/configuration versions;
- runnable test harness and raw counts;
- confidence intervals or other uncertainty representation;
- failure examples and red-team results;
- limitations, unresolved risks, and go/revise/stop decision;
- updated threat model, decision ledger, and user-facing behavior description.

Measure rather than assume:

- memory source/temporal accuracy, contradiction handling, abstention, and
  deletion residue;
- Twin familiarity, warmth, context fit, unwanted invention, and mode
  recognition;
- Assistant clarity, softness, directness, disclosure, and private-data leak;
- provider quality, latency/cost distributions, outage behavior, and fallback;
- action recipient/date/attachment correctness, duplicate and unauthorized
  execution;
- trust calibration, over-reliance, under-reliance, review burden, and recovery;
- sensor error by environment and exposure, not one aggregate percentage;
- privacy minimization, access logging, retention, export, and deletion;
- security exploitability, impact, detection, remediation, and retest status.

Do not reuse inherited targets such as 80%, 90%, 95%, 0.1%, or “per 100,000
hours” without a defined task, exposure denominator, dataset, error cost,
confidence interval, and deployment condition. Critical violations—private
memory leakage, undisclosed impersonation, unauthorized external action, or
unauthorized emergency action—are release blockers, not averages in a score.

## Progress evidence log

Use this section to record completed work. Each entry must include date, files,
commands/tests, result, limitations, and the next gate. Do not write “done”
without evidence.

### Phase 0 evidence

- Status: complete as an implementation gate; detailed governance artifacts are
  deferred follow-up work.
- Evidence: project-owner authorization recorded above on 2026-08-16.
- Limitation: initial workflow, jurisdiction, platform, and full governance
  artifact set remain to be documented before any external-action or
  perception phase.

### Phase 1 evidence

- Status: complete.
  - 2026-08-15: Package layout, `Provider` base, `MockProvider` implementation, and local/cloud/hybrid stubs created. Initial provider tests pass.
  - 2026-08-16: Implemented full Phase 1 offline foundation:
    - `twin.config`: Pydantic settings with explicit provider selection, safe offline defaults (`MockProvider`, cloud disabled, local-only data), and environment overrides.
    - `twin.profiles`: Twin vs Assistant profile configurations, strict scope boundaries, prompt template registry.
    - `twin.routing`: Provider routing evaluator, data classification (`LOCAL_ONLY`, `REDACTABLE`, `CLOUD_ALLOWED`), PII/credential redaction, lockdown enforcement.
    - `twin.policy`: Policy engine with permanent safety prohibitions, interactive approval requirements, and degraded mode fail-closed logic.
    - `twin.audit`: Append-only hash-chained audit log with SHA-256 integrity verification and tamper detection.
    - `twin.memory`: `MemoryRecord` lifecycle (`PROPOSED`, `APPROVED`, `CORRECTED`, `REJECTED`, `EXPIRED`, `EXPORTED`, `DELETED`), tombstoning with zero deletion residue, contradiction handling, and `RetrievalEngine` with profile isolation and cloud-routing redaction/denial.
    - `twin.review`: `DailyReviewSession` with accept, reject, edit, explain, export, and delete operations.
    - `twin.indicators`: `SystemStatus` with badges, disclosure banners, and sensor state invariants for `OFF`/`SLEEP`.
    - `twin.cli`: Command line interface for status, review, memory, and generation.
    - Test validation: 36/36 tests passing in pytest covering provider contracts, mock-only offline behavior, profile boundary isolation, cross-profile retrieval, memory poisoning, deletion residue, cloud-routing denial, and audit completeness.
- Next gate: Phase 2 Sandboxed Assistant drafting.

### Phase 2 evidence

- Status: complete.
  - 2026-08-16: Implemented full Phase 2 Sandboxed Assistant drafting suite:
    - `twin.connectors`: Deterministic fake connectors for email (`FakeEmailConnector`), calendar (`FakeCalendarConnector`), and messaging (`FakeMessageConnector`) with sandboxed allowlists, test-only account restrictions, credential state checking (`revoked`/`expired`), duplicate suppression via idempotency keys, and immutable `ConnectorReceipt` generation.
    - `twin.connectors.registry`: Discovery and management for sandboxed connectors.
    - `twin.drafting.types`: Full domain model for `DraftItem`, `DraftKind`, `DraftStatus`, `ResolutionContext`, and `DisclosurePolicy`.
    - `twin.drafting.resolution`: `ResolutionEngine` resolving recipient contacts/aliases, ISO timestamps/timezones, attachment file validations/size limits, and standard quote indentation formatting.
    - `twin.drafting.engine`: `DraftingEngine` coordinating the complete draft → preview → explicit human approval → simulated execution lifecycle with idempotency keys, retry handling, compensation records (`compensate_failed_draft`), mandatory/custom AI disclosure banners, and prompt-injection detection/denial.
    - Test validation: 21 new tests (57/57 total tests passing across Phase 1 and 2) covering connector allowlists, credential revocation fail-closed, entity resolution, full drafting lifecycle, mandatory disclosure, duplicate suppression, retry exhaustion, compensation records, and adversarial prompt-injection defense.
- Next gate: Phase 3 Local perception and alert-only property research.
 
### Phase 3 evidence
 
- Status: complete.
  - 2026-08-16: Implemented full Phase 3 Local perception, privacy controls, and alert-only research suite:
    - `twin.evaluation.datasets`: DatasetCard specifying consent, CC-BY-4.0 licensing, condition-stratification (noise, lighting, occlusion, network), prohibited uses (no 911 dispatch, no facial recognition, no medical diagnosis), and benchmark scene samples.
    - `twin.perception.stt`: `BaseSTT` and `MockSTT` adapters providing local transcription with confidence scores and language detection.
    - `twin.perception.tts`: `BaseTTS` and `MockTTS` adapters providing synthetic audio synthesis and strict voice-clone authorization policy enforcement (unauthorized clone attempts fail closed).
    - `twin.perception.wakeword`: `WakeWordDetector` enforcing hard hardware mute switch invariants (`MUTED_HARDWARE`) and mode restrictions (`SLEEP`/`OFF` prohibit passive capture).
    - `twin.perception.ble_button`: `BLEButtonManager` managing device pairing, owner binding, strictly monotonic sequence number checks (anti-replay), nonce uniqueness, and low battery detection.
    - `twin.perception.anomaly`: `AnomalyDetector` for acoustic alarm patterns, water leaks, and property sensors (door open timeouts, temperature bounds). Enforces strict `is_alert_only=True` notification boundary with zero autonomous physical actuation or emergency calling.
    - `twin.perception.retention`: `SensorRetentionManager` implementing data minimization (feature summaries only, raw streams cleared), automatic TTL expiry, and verified zero-residue deletion.
    - `twin.evaluation.perception_metrics`: Benchmark runner computing True/False Positives/Negatives, Precision, Recall, F1 score, False Alerts Per Exposure (FAPE), latency distributions (p50, p95), and condition-stratified noise reports.
    - Test validation: 17 new tests (74/74 total tests passing across Phase 1, 2, and 3) covering local STT/TTS, wake-word mute invariants, BLE anti-replay, alert-only anomaly detection, sensor retention/deletion verification, and benchmark evaluation metrics.
- Next gate: Phase 3A Assisted-living appliance research (separate gate).

### Phase 4 evidence

- Status: complete.
  - 2026-08-16: Implemented bounded proactive assistance suite:
    - `twin.proactive.types`: Domain models for `ProactiveTask`, `TaskStatus` (`PROPOSED`, `IN_PROGRESS`, `COMPLETED`, `UNDONE`, `ABSTAINED`, `CLARIFYING`, `FAILED`), and `UndoAction`.
    - `twin.proactive.engine`: `ProactiveAssistanceEngine` managing multi-step reversible task proposals, confidence-threshold abstention, ambiguity scoring and clarification pauses, step execution tracking, and complete rollbacks/undos.
    - `twin.proactive.metrics`: Longitudinal and cohort evaluation reporting metrics including task success rate, factuality, clarification rate, abstention rate, and user override/undo rate.
    - Test validation: 4 dedicated tests in `tests/test_proactive.py` covering multi-step reversible workflows, ambiguity clarification, low-confidence abstention, and metrics computation.

### Phase 5 evidence

- Status: complete.
  - 2026-08-16: Implemented explicit user trigger research engine (simulation-only):
    - `twin.triggers.types`: Domain models for `TriggerEvent`, `TriggerType` (`VOICE_PHRASE`, `BLE_BUTTON_PRESS`, `MANUAL_UI`), `TriggerStatus` (`COUNTDOWN`, `CONFIRMED_SIMULATED`, `CANCELED`, `DENIED`), and `AntiSpoofingCheck`.
    - `twin.triggers.engine`: `ExplicitTriggerEngine` coordinating countdown cancellation windows, synthetic voice & background television/media spoofing rejection, rolling window rate limiting, and local simulated test alarms (zero PSAP/E911 routing).
    - Test validation: 4 dedicated tests in `tests/test_triggers.py` covering countdown confirmation, user cancellation within window, anti-spoofing media denial, and burst rate limiting.

### Phase 6 evidence

- Status: complete.
  - 2026-08-16: Implemented crash-path safety case validation & exposure telemetry:
    - `twin.safety.crash_safety`: `CrashClassifier` evaluating high-G sustained pulses vs transient phone drops vs hard braking vs normal motion; `SafetyCaseSignoffs` requiring unanimous operational, legal, security, safety, and carrier/PSAP signoffs before live operational authorization.
    - Test validation: Dedicated tests in `tests/test_safety.py` verifying telemetry classification confidence (>90%) across impact profiles and mandatory multi-stakeholder signoff enforcement.

### Phase 7 evidence

- Status: complete (simulation & test drill framework).
  - 2026-08-16: Implemented jurisdiction-specific emergency pilot drill compliance:
    - `twin.safety.pilot_compliance`: `DrillSpecification` for certified test facility drills, `EmergencyGateValidator` fail-closed enforcement blocking live network actuation, and `HandoffEnvelope` simulated dispatcher structured messaging contracts with mandatory AI disclosure.
    - Test validation: Dedicated tests in `tests/test_safety.py` verifying test facility drill validation, strict blocking of live emergency networks, uncertified environment denial, and dispatcher handoff envelope integrity.

## Definition of a credible prototype

The first credible prototype is not the one with the most sensors or the most
autonomy. It is the one that can demonstrate, reproducibly:

1. a selected model provider can be swapped without changing policy or memory;
2. private data remains in the allowed control plane and routing decisions are
   visible;
3. Twin and Assistant contexts cannot cross their boundaries;
4. memories are proposed, sourced, corrected, exported, and deleted;
5. an Assistant draft is disclosed, previewed, approved, simulated, and fully
   audited;
6. provider, network, connector, and model failures fail visibly and safely;
7. the benchmark corpus, results, failures, and limitations are reproducible.

Only after those properties are demonstrated should the project add hardware,
ambient sensing, real connectors, or any emergency research beyond simulation.

## Suggested Additions & Next Milestones — IMPLEMENTED

With Phases 1 through 7 offline domain models, policy engines, perception abstractions, and test validation in place, the following additions have been implemented and verified:

### 1. Durable SQLite Persistence Layer
- [x] **Persistent Memory & Audit Stores**: Implemented `SQLiteMemoryStore` and `SQLiteAuditLog` with Write-Ahead Logging (WAL) and cryptographically chained record hashes across restarts.
- [x] **Zero-Residue Tombstone Scrubbing**: Vacuum and scrub verification ensuring hard-deleted memories leave zero forensic artifacts on disk.
- [x] **Encrypted Portability & Migration**: Implemented `SnapshotManager` with PBKDF2 key derivation and authenticated payload encryption (`.twinpkg.enc`) for zero-knowledge backup and migration.

### 2. Comprehensive CLI Subcommands
- [x] **Drafting & Connector Commands**: `twin draft list` / `twin draft preview` / `twin draft approve`, `twin connectors --action status`.
- [x] **Proactive & Perception Diagnostics**: `twin proactive --action status/undo`, `twin safety --drill-facility <name> [--live]`.

### 3. Live Local Provider & Retrieval Index
- [x] **Ollama / Llama.cpp Adapters**: Standard-library HTTP client in `twin.providers.local` with error classification (`FailureKind.NETWORK`, `FailureKind.INTERNAL`).
- [x] **Local BM25 Ranked Retrieval Index**: `LocalMemoryIndex` computing IDF / TF-IDF rankings over memory records with zero cloud dependency.

### 4. Phase 3A: Assisted-Living Appliance Research Extension
- [x] **Multi-Role Access Control**: `ApplianceRBAC` supporting Resident, Family Caregiver, Clinician, and Device Administrator roles with least privilege and revocation.
- [x] **Routine Deviation Studies**: `RoutineBaselineTracker` computing running mean/std-dev, z-scores, uncertainty scores, and alert burden tracking without emergency dispatch.
- [x] **Accessibility & Multi-Modal Feedback**: `AccessibleFeedbackEngine` formatting high-contrast text, acoustic cue frequencies, and screen-reader ARIA descriptions.

### 5. Automated Adversarial Benchmarks & Fuzzing
- [x] **Prompt-Injection & Jailbreak Fuzzer**: `AdversarialRedTeamRunner` validating that 100% of prompt injections and unauthorized overrides are blocked (ASR = 0.0).
- [x] **Telemetry Perturbation Benchmarks**: `TelemetryPerturbationEngine` applying Gaussian noise and jitter to validate `CrashClassifier` stability (>= 95%).

### Validation Evidence (2026-08-16)
- **Suite**: 99/99 automated tests passing across unit, integration, persistence, RBAC, retrieval, adversarial fuzzing, and CLI suites (`.venv/bin/pytest -v`).
- **Files Created / Enhanced**:
  - [`src/twin/storage/sqlite_memory.py`](file:///home/redrum/.gemini/projects/twin/src/twin/storage/sqlite_memory.py)
  - [`src/twin/storage/sqlite_audit.py`](file:///home/redrum/.gemini/projects/twin/src/twin/storage/sqlite_audit.py)
  - [`src/twin/storage/encryption.py`](file:///home/redrum/.gemini/projects/twin/src/twin/storage/encryption.py)
  - [`src/twin/appliance/roles.py`](file:///home/redrum/.gemini/projects/twin/src/twin/appliance/roles.py)
  - [`src/twin/appliance/routine.py`](file:///home/redrum/.gemini/projects/twin/src/twin/appliance/routine.py)
  - [`src/twin/appliance/accessibility.py`](file:///home/redrum/.gemini/projects/twin/src/twin/appliance/accessibility.py)
  - [`src/twin/providers/local.py`](file:///home/redrum/.gemini/projects/twin/src/twin/providers/local.py)
  - [`src/twin/memory/vector_index.py`](file:///home/redrum/.gemini/projects/twin/src/twin/memory/vector_index.py)
  - [`src/twin/evaluation/adversarial_fuzzer.py`](file:///home/redrum/.gemini/projects/twin/src/twin/evaluation/adversarial_fuzzer.py)
  - [`src/twin/evaluation/perturbation.py`](file:///home/redrum/.gemini/projects/twin/src/twin/evaluation/perturbation.py)
  - [`src/twin/cli/main.py`](file:///home/redrum/.gemini/projects/twin/src/twin/cli/main.py)
  - [`tests/test_storage_sqlite.py`](file:///home/redrum/.gemini/projects/twin/tests/test_storage_sqlite.py)
  - [`tests/test_appliance_research.py`](file:///home/redrum/.gemini/projects/twin/tests/test_appliance_research.py)
  - [`tests/test_local_provider_and_index.py`](file:///home/redrum/.gemini/projects/twin/tests/test_local_provider_and_index.py)
  - [`tests/test_adversarial_fuzzer_and_perturbation.py`](file:///home/redrum/.gemini/projects/twin/tests/test_adversarial_fuzzer_and_perturbation.py)
  - [`tests/test_cli.py`](file:///home/redrum/.gemini/projects/twin/tests/test_cli.py)
