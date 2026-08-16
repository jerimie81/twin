# Twin research plan and approved-source map

**Purpose:** execute the requested research in two passes without relying on unvalidated claims in the originating documents. This is the manual replacement for the unavailable Gemini planning pass.

**Status:** Pass 1 reviewed; Pass 2 underway.  
**Date:** 2026-08-14  
**Scope:** one-user product concept; initial launch jurisdiction and device platform remain open. A later research track now considers a self-contained, owner-installed appliance for elderly, medically restricted, or otherwise at-risk users. This is a research direction, not a medical-device or remote-care product claim.

## Pass 1: research questions and source map

| Track | Questions to answer | Approved source categories | Initial primary sources | Evidence output |
|---|---|---|---|---|
| Technical feasibility | Can a bounded, offline-capable pipeline meet device, latency, availability, and integration constraints? | Official OS/API/device docs; standards; reproducible peer-reviewed work | Apple Messages docs; Google Calendar OAuth/quota docs; Bluetooth SIG security guidance; NIST IoT baselines | Capability matrix, dependency register, failure-injection results |
| Personality and memory | Which memory representations preserve provenance, correction, context, and deletion? | Peer-reviewed HCI/AI research; benchmark papers; NIST AI RMF | AAAI Mem-PAL; NIST AI RMF; CHI trust/failure research | Memory schema, held-out corpus, mode-boundary tests |
| Voice/camera/Bluetooth/sensors | What are error modes under noise, replay, occlusion, power/network loss, and device drift? | NIST biometric guidance; standards; official hardware docs; peer-reviewed evaluations | NIST SP 800-63-4; ISO/IEC 30107-1; Bluetooth SIG | Condition-stratified reliability plan; no invented targets |
| HCI/trust | Can users recognize mode, confidence, disclosure, approval, and failure state? | Peer-reviewed CHI/HCI studies; NIST human-AI guidance | Mercurio et al. CHI 2023; Zhan et al. ACM 2024; NIST AI RMF Appendix C | Preregistered human study and calibrated-reliance measures |
| Privacy/consent/biometrics | What data is collected about owner, household, bystanders, children, workers, and recipients? | Statutes, regulations, regulator enforcement/guidance | GDPR; EU AI Act; California Penal Code §632; Illinois eavesdropping/BIPA; FTC Alexa/Ring | Data-flow map, consent matrix, DPIA/PIA questions, deletion proof |
| Cybersecurity | Can an attacker alter memory, impersonate owner, seize connectors, spoof sensors, or trigger emergency action? | NIST CSF, NIST IoT guidance, Bluetooth security, CISA PSAP guidance | NIST CSF 2.0; NISTIR 8259; Bluetooth SIG; CISA 911 guide | STRIDE/abuse-case model, security requirements, red-team plan |
| Emergency/E911 | Can the chosen carrier route calls, deliver location, support callback/handoff, and authorize safe tests? | FCC rules/orders; 911.gov; carrier/PSAP documentation; NENA/APCO/standards | FCC 47 CFR/order materials; 911.gov FAQ; Twilio emergency docs; NG911 standards review | Jurisdiction-specific safety case; simulation and authorized test protocol |
| Crash detection | What sensor evidence and exposure data justify a separate crash pathway? | NHTSA research; vehicle/eCall regulations; standards; approved datasets | NHTSA AACN report/roadmap; EU eCall Regulation 2015/758 | Crash/non-crash dataset specification; independent validation plan |
| Third-party dependencies | Which APIs are permitted, rate-limited, revocable, and replaceable? | Official API docs and terms | Google Calendar; Apple Messages; Twilio | Connector register with scope, quota, sandbox, outage, exit path |
| Product/commercial scope | Which low-consequence workflow has repeat value without high-consequence liability? | User research; market evidence clearly labeled secondary; cost/ops analysis | Primary user/recipient studies; vendor pricing/terms | v1 charter, non-goals, pricing hypotheses, go/no-go ledger |
| Assisted-living appliance | Can a local appliance provide accessible, resilient observation and caregiver notifications without becoming surveillance, diagnosis, or remote control? | Accessibility standards; official modem/OS/hardware docs; privacy and medical-device guidance; HCI/gerontology research | To be selected after jurisdiction and user group are fixed | Caregiver/household consent model, hardware requirements, routine-alert study, degraded-mode safety case |

## Evidence classification rules

- **Verified fact:** directly stated in a statute, regulation, official government/standards/vendor document, or reproducible source.
- **Research finding:** result of a named peer-reviewed study; limited to its sample, task, and context.
- **Vendor claim:** official product documentation; not independent validation.
- **Recommendation:** design choice made to reduce risk or scope.
- **Inference:** reasoned conclusion from multiple sources; uncertainty and jurisdictional limits must be stated.

No performance threshold is accepted without a task definition, exposure denominator, dataset composition, error costs, confidence interval, and deployment conditions. Emergency and biometric thresholds require an additional safety review.

## Pass 2: execution order

1. Freeze v1 non-goals and choose one jurisdiction/device platform.
2. Build the data-flow, consent, retention, deletion, and connector registers.
3. Complete the threat model and abuse-case test corpus before external actions.
4. Run offline Twin/Assistant mode and memory-boundary tests.
5. Run sandbox connector tests with prompt injection, duplicate sends, revoked credentials, and outages.
6. Run HCI studies on mode recognition, disclosure, confidence, correction, and trust recovery.
7. Research sensing reliability using staged, consented conditions and licensed/public datasets.
8. Research explicit trigger and crash pathways separately; do not infer emergencies from passive A/V.
9. Consult counsel, carrier/vendor, and PSAP/ECC before any emergency integration.
10. Study the assisted-living appliance as a separate deployment profile: user capability, caregiver roles, hardware, connectivity, power, sensor consent, and alert consequences.
11. Publish a phase evidence report and go/revise/stop decision.

## Phase deliverables and gates

### Phase 0: governance

Deliverables: product charter, prohibited behaviors, jurisdiction memo, consent matrix, retention policy, threat model, connector register, incident plan.

Gate: no critical unresolved blocker for the narrow v1 workflow.

### Phase 1: offline foundation

Deliverables: Twin/Assistant namespaces, provenance memory, correction/review, export/delete, benchmark harness.

Gate: critical cross-profile/tool leakage is zero in the release corpus; high-sensitivity answers cite provenance or abstain; review burden is measured.

### Phase 2: sandbox actions

Deliverables: test-only mail/calendar/message connectors, preview/approval, idempotency, receipts, rollback/compensation, injection tests.

Gate: zero unauthorized sends in automated and adversarial tests; connector scopes and revocation verified.

### Phase 3: local perception

Deliverables: staged camera/audio/BLE tests, privacy indicators, minimization, alert-only workflows.

Gate: precision/recall and false-alert burden reported by condition; no emergency action path.

### Phase 3A: resilient assisted-living appliance research

Deliverables: appliance threat model; local/offline data-flow design; battery, modem, SIM/eSIM, Wi-Fi, and recovery requirements; accessible setup and consent flows; caregiver roles and notification matrix; routine-baseline and fall-signal study plan; smart-home monitoring integration with read-only permissions; manual fallback and outage runbook.

Constraints: the device may monitor approved sensors and cameras, but it may not unlock doors, actuate appliances, diagnose a medical condition, silently record, or treat a behavioral deviation as proof of an emergency. Routine changes produce reviewable, confidence-labeled notifications to approved recipients, not autonomous medical conclusions.

Gate: affected users and caregivers understand what is sensed, who receives alerts, and what happens during power/network/device failure; accessibility, consent, privacy, security, and false-alert burden have evidence; no claim of six-hour uptime or fall-detection safety is made until hardware-in-loop and longitudinal testing supports it.

### Phase 4: bounded autonomy

Deliverables: allowlisted reversible actions, longitudinal trust study, failure-recovery evidence.

Gate: users understand active mode, approval state, confidence class, and undo path; critical failure remains zero.

### Phase 5: emergency research

Deliverables: phrase/button/manual trigger simulation, coercion/accessibility tests, carrier/PSAP interview record, authorized test protocol.

Gate: no live deployment claim until written operational, legal, security, and safety approval exists.

## Current blockers

- Gemini planning pass unavailable because the local CLI requires interactive authentication.
- Target jurisdiction and primary mobile/carrier platform are unspecified.
- No consented sensor corpus, crash/non-crash exposure dataset, or PSAP-approved test environment is present.
- No vendor/connector terms register or deletion-verification evidence is present.
- No independent legal opinion or product-liability/safety review is present.

## Current research decision

Proceed with Phases 0–2 as offline/sandbox research. Keep passive emergency inference, property-to-911, live E911, undisclosed voice-clone calls, face recognition, emotion inference, and hidden recording out of scope. Treat crash detection as a separate safety program, not a normal feature increment.
