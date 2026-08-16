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

models, or a hybrid route through one provider interface. Do not make "local

model" or "cloud model" a permanent product assumption before benchmarking.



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

low-consequence workflow.



**Decision (locked 2026-08-16):** the initial workflow is **summarize

user-approved messages and draft a response**. Calendar-conflict summarization

is deferred — do not build it into Phase 1 scope. Any implementation, test, or

demo work must target only the message-summarize-and-draft path until this

boundary is revisited.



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



- [x] Select the single initial workflow (see [PRODUCT_CHARTER.md](docs/governance/PRODUCT_CHARTER.md#1-selected-initial-workflow)).
- [x] Record the six resolved design decisions above in the product charter and acceptance tests (see [PRODUCT_CHARTER.md](docs/governance/PRODUCT_CHARTER.md#3-the-six-resolved-design-decisions)).
- [x] Select one primary device/OS platform (see [PRODUCT_CHARTER.md](docs/governance/PRODUCT_CHARTER.md#21-primary-device--os-platform)).
- [x] Select the initial launch jurisdiction for research purposes (see [PRODUCT_CHARTER.md](docs/governance/PRODUCT_CHARTER.md#22-initial-research-launch-jurisdiction)).
- [x] Write the product charter, non-goals, prohibited behaviors, and user roles (see [PRODUCT_CHARTER.md](docs/governance/PRODUCT_CHARTER.md)).
- [x] Create a data-flow map covering input, storage, retrieval, model provider, connector, audit, export, backup, and deletion paths (see [DATA_FLOW_MAP.md](docs/governance/DATA_FLOW_MAP.md)).
- [x] Create a consent matrix for owner, household members, visitors, workers, children, recipients, caregivers, and administrators (see [CONSENT_MATRIX.md](docs/governance/CONSENT_MATRIX.md)).
- [x] Create a retention/deletion policy, including embeddings, caches, logs, backups, provider copies, and derived summaries (see [RETENTION_AND_DELETION_POLICY.md](docs/governance/RETENTION_AND_DELETION_POLICY.md)).
- [x] Define active, sleep, off, and migration states, including sensor, queue, network, and provider behavior for each state (see [OPERATING_STATES.md](docs/governance/OPERATING_STATES.md)).
- [x] Define the encrypted portability contract for export/import, backup, restore, device migration, provider migration, and deletion verification (see [PORTABILITY_CONTRACT.md](docs/governance/PORTABILITY_CONTRACT.md)).
- [x] Define the ownership and consent policy for personality data, voice, embeddings, recordings, derived profiles, provider retention, and model training (see [OWNERSHIP_AND_PERSONALITY_POLICY.md](docs/governance/OWNERSHIP_AND_PERSONALITY_POLICY.md)).
- [x] Define sensitive-space capture rules and physical/software privacy indicators; test that off/sleep states cannot silently capture (see [SENSITIVE_SPACE_AND_INDICATORS.md](docs/governance/SENSITIVE_SPACE_AND_INDICATORS.md)).
- [x] Define the owner-facing relationship policy and external Assistant disclosure/voice policy (see [RELATIONSHIP_AND_DISCLOSURE_POLICY.md](docs/governance/RELATIONSHIP_AND_DISCLOSURE_POLICY.md)).
- [x] Create a threat model covering stolen devices, account takeover, prompt injection, memory poisoning, provider compromise, connector compromise, replayed voice, BLE attacks, and coercion (see [THREAT_MODEL.md](docs/governance/THREAT_MODEL.md)).
- [x] Create a connector/dependency register with scope, terms, sandbox, quotas, revocation, outage behavior, and replacement path (see [CONNECTOR_REGISTER.md](docs/governance/CONNECTOR_REGISTER.md)).
- [x] Create an incident-response and kill-switch runbook (see [INCIDENT_RESPONSE_AND_KILLSWITCH.md](docs/governance/INCIDENT_RESPONSE_AND_KILLSWITCH.md)).
- [x] Create a decision ledger with evidence classification and open blockers (see [DECISION_LEDGER.md](docs/governance/DECISION_LEDGER.md)).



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



## Phase 7:
