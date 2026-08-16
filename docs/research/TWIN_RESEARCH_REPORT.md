# Twin: Evidence-Grounded Feasibility, Safety, and Product Research Report

**Status:** research report, not legal advice or a safety case  
**Research date:** 2026-08-13; assisted-living direction added 2026-08-14  
**Originating documents reviewed:** `design_challenges.md`, `minimax-twin_V1.chat`, `original_thought.chat`, and `twin_research.txt`  
**Important limitation:** the originating documents are treated as hypotheses and design intent. Their claims, metrics, architecture choices, and legal assumptions are not validation.

**Two-pass method note:** the requested Gemini planning pass was attempted on 2026-08-13, but the local CLI stopped at an interactive authentication prompt and returned no plan. The existing `twin_research.txt` outline was therefore reviewed as an unapproved hypothesis list, and this report was independently researched against the source map below. No Gemini output is represented as evidence.

## A. Executive summary

Twin is technically feasible as a bounded, user-owned assistant that combines consented memory, speech input/output, a two-profile interaction model, and sandboxed digital actions. It is not presently justified as an always-on surveillance system, an autonomous emergency judge, a voice-impersonation service, or a general-purpose physical-world controller.

The most viable v1 is a single-user, local-first assistant with:

- an explicit **Twin** mode for the owner: familiar, warm, personalized, and low-consequence;
- a separate **Assistant** mode for external communication: clearly AI, softer, direct, logical, professional, and configurable;
- consented, source-attributed memory with review, correction, export, and deletion;
- draft-first email/calendar/message workflows using test accounts and allowlists;
- explicit disclosure in outbound communication and no undisclosed user voice clone;
- no passive audio/video emergency inference;
- no live E911 deployment until carrier/PSAP, legal, safety, security, and operational evidence exists.

This is a recommendation, not a verified market fact. It follows from the risk asymmetry: a wrong draft is recoverable; an unauthorized message, surveillance recording, false emergency call, or missed emergency can cause irreversible harm. NIST’s AI Risk Management Framework treats validity, reliability, safety, security, accountability, transparency, privacy, and fairness as socio-technical properties that must be evaluated in context; it does not supply universal pass thresholds. [Verified fact, 2023, NIST AI RMF 1.0](https://www.nist.gov/itl/ai-risk-management-framework)

The originating documents get the central product insight right: the system must earn autonomy through evidence. They do not yet establish that the proposed sensing, memory, personality, voice, API, emergency, or legal pathways work.

## B. What the current design gets right

1. **Mode separation.** Separating the owner-facing Twin from the external Assistant is a sound safety and HCI boundary. It reduces leakage of private jokes, memories, and voice identity into external actions. This is a recommendation supported by the risk of anthropomorphic over-trust and impersonation; it is not a measured result for this product.

2. **No undisclosed voice-clone calls.** This is the correct default. The FCC has held that AI-generated voices fall within the TCPA’s artificial/prerecorded-voice rules for covered calls, and its rules require identification/disclosure information in relevant artificial/prerecorded voice messages. [Verified fact, 2024, FCC](https://docs.fcc.gov/public/attachments/FCC-24-17A1.pdf) A product may face additional state, consent, fraud, contract, platform, and recipient-context constraints.

3. **No passive emergency inference.** Removing “raised voices + keywords = silent 911” is essential. Passive audio/video is ambiguous, spoofable, privacy-invasive, and vulnerable to false dispatch. The product constraint is a safety requirement, not a claim that explicit triggers are automatically safe.

4. **Default observe/propose/wait behavior.** Reversibility, previews, approvals, audit trails, and graceful degradation are appropriate design principles. NIST specifically recommends defining human roles and oversight and measuring risks across the lifecycle. [Verified fact, 2023, NIST](https://airc.nist.gov/airmf-resources/airmf/appendices/app-c-ai-risk-management-and-human-ai-interaction/)

5. **Daily review as a first-class control.** User correction is necessary to distinguish an approved preference from an accidental observation, inference, or poisoned memory. Whether users will sustain the habit is an open HCI question.

6. **Phase gates.** The proposed roadmap correctly recognizes that capability should not imply authorization. The gates need operational definitions, confidence intervals, exposure denominators, subgroup analysis, and a blocking policy for critical failures.

## C. Unsupported assumptions and contradictions

### Claims that must not be carried forward as facts

| Originating claim or proposal | Assessment |
|---|---|
| “Every component is buildable today” | **Unsupported/incomplete.** Individual components exist, but end-to-end reliability, consent, platform permissions, emergency operations, and liability are separate questions. |
| “On-device processing solves privacy” | **False as a general proposition.** It can reduce cloud exposure, but does not eliminate recording, inference, bystander consent, household privacy, access control, deletion, or compelled-disclosure issues. The FTC’s Ring/Alexa actions show that collection, human access, retention, training use, and deletion all matter. [Verified fact, 2023–2024, FTC](https://www.ftc.gov/business-guidance/blog/2023/06/hey-alexa-what-are-you-doing-with-my-data) |
| “You can clone your own voice legally” | **Overbroad legal assumption.** Ownership/consent to create a clone does not resolve outbound-call consent, deception, biometric/privacy, publicity, employment, platform, fraud, or recipient issues. |
| “Voice biometric lock” authorizes emergency action | **Unsafe assumption.** Voice can be replayed, synthesized, overheard, distorted, coerced, or misrecognized. NIST’s current digital identity guidance says voice comparison shall not be used as a biometric authenticator in the referenced authentication context. [Verified fact, 2025, NIST SP 800-63-4](https://pages.nist.gov/800-63-4/sp800-63b.html) |
| “A Bluetooth button cannot be remotely attacked” | **False.** Pairing, firmware, radio, mobile OS, account, and physical-loss attacks remain. Bluetooth SIG recommends secure configuration and Secure Connections; the guide is guidance, not proof of a particular device’s security. [Verified fact, 2020, Bluetooth SIG](https://www.bluetooth.com/download/bluetooth-security-and-privacy-best-practices-guide/) |
| “Crash false-positive target <0.1%” or “airbag-equivalent <1 per 100,000 hours” | **Invented/unjustified metric in the design record.** No dataset, exposure, definition, confidence interval, product comparator, or deployment conditions are supplied. Replace with a study-derived operating point. |
| “Twilio E911 is unacceptable because it is VoIP” | **Incorrectly categorical.** Twilio documents U.S./Canadian Basic 911/E911 routes, registered emergency addresses, MSAG validation, callback/webhook requirements, and test-number/controlled-call procedures. That does not make it suitable for Twin, nor does it establish mobile E911 equivalence. [Verified fact, current vendor documentation accessed 2026-08-13, Twilio](https://static0.twilio.com/docs/voice/tutorials/emergency-calling-for-programmable-voice) |
| “Live video streaming to a dispatcher” | **Unverified operational assumption.** A call path, PSAP interface, audio handoff, location delivery, recording policy, and dispatcher capability must each be proven with the target jurisdiction. |
| “Verified property break-in can call 911” | **Not allowed by the preserved constraint without further safety case.** Property analytics are not a substitute for explicit emergency authorization; retain alert/contact workflows only in v1. |
| “Two-party consent applies in Illinois, Florida, California, and most Europe” | **Too broad.** Recording law depends on communication, expectation of privacy, parties, location, device, exceptions, and conflict-of-law rules. California Penal Code §632 and Illinois §§14-1/14-2 are primary examples; counsel must map the actual deployment. [Verified fact, California current code](https://leginfo.legislature.ca.gov/faces/codes_displaySection.xhtml?lawCode=PEN&sectionNum=632), [Verified fact, Illinois current code](https://www.ilga.gov/legislation/ILCS/details?ActID=1876&ActName=Criminal+Code+of+2012.&ChapAct=720+ILCS+5%2F&Chapter=CRIMINAL+OFFENSES&ChapterID=53&MajorTopic=RIGHTS+%26+REMEDIES&SeqEnd=35399999&SeqStart=34200000) |

### Contradictions to resolve

- “Passive audio/video never triggers emergency response” conflicts with the proposed crash path unless crash detection is a separately specified, validated safety subsystem rather than a general model inference.
- “Explicit trigger only” conflicts with requiring voice biometrics. Use a phrase plus a non-voice possession/confirmation factor where feasible; treat the phrase as an intent signal, not identity proof.
- “Never record sensitive spaces” conflicts with always-on microphones/cameras unless there are enforceable hardware privacy states, visible indicators, context rules, and verified deletion.
- “External Assistant is disclosed” conflicts with a configurable “never disclose” mode. The safe default should be disclosure; any reduction requires per-recipient consent, policy review, and jurisdictional analysis.
- “User owns personality data” is a product promise, not a legal conclusion. Ownership, controller/processor roles, licenses, model-training use, vendor retention, export, deletion, and derived embeddings need contracts and technical enforcement.

## D. Technical architecture assessment

### Recommended architecture

Use a policy-enforced state machine, not an unconstrained agent loop:

`input -> consent/context filter -> provenance store -> bounded interpretation -> memory proposal -> user review/policy gate -> draft/proposal -> explicit approval -> connector executor -> receipt/audit -> correction`

Keep these planes separate:

1. **Sensor plane:** local wake-word/intent capture, camera/sensor adapters, timestamps, health status, ephemeral buffers.
2. **Evidence plane:** immutable event provenance, consent state, source confidence, retention deadline, and deletion status.
3. **Memory plane:** working, episodic, and semantic records; every durable item has source, subject, scope, confidence, expiry, and correction history.
4. **Profile plane:** Twin and Assistant are distinct namespaces, prompts, retrieval filters, voices, tool permissions, and audit identities.
5. **Policy plane:** capability, recipient, jurisdiction, consent, sensitivity, rate, approval, and emergency restrictions.
6. **Action plane:** idempotent connectors with dry-run, preview, allowlist, timeout, retry, rollback/compensation, and receipt.
7. **Evaluation plane:** versioned test cases, model/device/firmware versions, blinded ratings, red-team results, and release gates.

### Personality and memory

Start with structured preference records plus retrieval, not fine-tuning on raw private conversations. A durable fact should look like: subject, value, context, source references, confidence, last-confirmed time, expiry, access scope, and user decision. Contradictions should remain visible instead of being silently averaged.

Evaluate personality as contextual fit and user control—not “deception” or a human-versus-AI imitation contest. Test whether the user can tell which mode is active, what data was used, and how to correct it. Recent work on long-term personalized dialogue proposes hierarchical memory and benchmarks, but it is research evidence rather than proof of production reliability. [Research finding, 2026, AAAI Mem-PAL](https://ojs.aaai.org/index.php/AAAI/article/view/40385)

### Voice, camera, Bluetooth, and sensors

- **Speech recognition:** test word error rate and command error by noise, distance, accent, whisper, stress, overlap, TV/audio replay, network loss, and device placement. Wake-word false activations need an exposure denominator such as hours of monitored audio, not “per day” without conditions.
- **TTS:** measure intelligibility, latency, interruption handling, disclosure, pronunciation of names/addresses, and behavior during degraded network conditions. Do not use the cloned voice for undisclosed external calls.
- **Voice authentication:** do not make it the sole gate for emergency or irreversible actions. Test replay, synthesis, coercion, shared speakers, false acceptance, false rejection, and demographic performance. Use a physical possession factor and/or manual confirmation for normal actions.
- **Camera:** quantify per-event precision/recall, occlusion, lighting, weather, camera motion, frame loss, timestamp integrity, and privacy masking. Face recognition and emotion inference are out of v1 scope.
- **Bluetooth button:** require authenticated pairing, encrypted transport, unique device identity, secure firmware update, battery/last-seen state, press-duration/debounce, physical-loss revocation, and offline behavior. A button event is a trigger signal, not proof that the user is safe or that a particular emergency exists.
- **Crash pathway:** treat as a dedicated product safety case with sensor provenance, vehicle/device coverage, crash and non-crash exposure data, cancellation behavior, location confidence, network/power failure handling, and independent review. No threshold can be selected from the current documents.

### Reliability and graceful degradation

Every user-visible capability must expose state: listening/offline/degraded, active mode, source, confidence class, pending approval, and last successful sync. Cloud failure must fail closed for external actions. Emergency research must not depend on a cloud LLM, live camera upload, or a single GPS reading.

## E. Legal, privacy, consent, and liability analysis by jurisdiction

This is issue-spotting, not legal advice. A launch needs counsel in each target jurisdiction and context.

### United States federal

- The TCPA and FCC rules apply to artificial/prerecorded voice calls; AI voice is not a general exemption. Prior express consent, identification, emergency-purpose exceptions, opt-out, and call-purpose facts matter. [Verified fact, 2024, FCC](https://docs.fcc.gov/public/attachments/FCC-24-17A1.pdf)
- FTC enforcement shows that sensitive voice/video collection, retention, human review, training use, security, and deletion representations can create consumer-protection exposure. [Verified fact, 2023–2024, FTC](https://www.ftc.gov/business-guidance/blog/2023/06/hey-alexa-what-are-you-doing-with-my-data)
- COPPA issues arise if children’s voice/video or accounts are collected; the Alexa matter is a warning against indefinite retention and weak deletion practices. [Verified fact, 2023, FTC/DOJ](https://www.ftc.gov/legal-library/browse/cases-proceedings/amazoncom-alexa-us-v-timeline-item-2023-05-31)
- HIPAA, FERPA, workplace rules, attorney-client privilege, religious confidentiality, state biometric/privacy laws, tort law, product liability, and recording statutes may apply depending on deployment and participants. Do not collect medical/legal/religious conversations by default.

### California

California Penal Code §632 prohibits intentionally recording a confidential communication without consent of all parties, subject to statutory details and exceptions. The statute defines confidentiality by reasonable expectations, so “on-device” does not answer the question. [Verified fact, current code accessed 2026-08-13](https://leginfo.legislature.ca.gov/faces/codes_displaySection.xhtml?lawCode=PEN&sectionNum=632)

California privacy compliance must separately assess personal information, sensitive personal information, voice recordings, precise geolocation, deletion/access/correction, sale/share, service-provider contracts, minors, and notice. This report does not assume that a user’s consent authorizes collecting everyone else’s data.

### Illinois

Illinois eavesdropping law addresses surreptitious recording/transmission of private conversations and generally requires consent of all parties in the statutory situations. Illinois BIPA defines a biometric identifier to include a voiceprint and regulates collection/use/disclosure/retention. [Verified fact, Illinois General Assembly](https://www.ilga.gov/legislation/ILCS/fulltext?DocName=074000140K10), [Verified fact, Illinois General Assembly](https://www.ilga.gov/legislation/ILCS/details?ActID=1876&ActName=Criminal+Code+of+2012.&ChapAct=720+ILCS+5%2F&Chapter=CRIMINAL+OFFENSES&ChapterID=53&MajorTopic=RIGHTS+%26+REMEDIES&SeqEnd=35399999&SeqStart=34200000)

### Florida

Florida’s Security of Communications Act is a jurisdiction-specific recording issue and should be reviewed against the current statute and facts of each conversation. [Primary statute, current-code check required before launch](https://www.leg.state.fl.us/statutes/index.cfm?App_mode=Display_Statute&URL=0900-0999/0934/Sections/0934.03.html). Do not rely on a one-party/two-party label without counsel.

### European Union/EEA

GDPR defines biometric data as technically processed physical, physiological, or behavioral characteristics used to allow/confirm unique identification and restricts special-category processing; consent must be specific, informed, affirmative, and purpose-linked. [Verified fact, 2016, EUR-Lex GDPR Articles 4 and 9](https://eur-lex.europa.eu/eli/reg/2016/679/art_4/par_1/oj)

The EU AI Act requires disclosure when people interact with AI in applicable contexts and requires disclosure for deepfake audio/video; it also identifies reliability concerns with emotion inference and restricts/prohibits certain biometric/emotion uses, with scope depending on deployment and exemptions. [Verified fact, Regulation published 2024-07-12, EUR-Lex](https://eur-lex.europa.eu/eli/reg/2024/1689/)

For an EU launch, conduct a DPIA where required, define controller/processor roles, data minimization, lawful basis, special-category analysis, international transfers, data-subject rights, child handling, retention, human oversight, and incident response. Face recognition, emotion inference, and ambient recording should be excluded from v1.

### UK and other jurisdictions

The UK GDPR/Data Protection Act, Investigatory Powers and communications rules, biometric guidance, and local recording law require a separate analysis. Canada, Australia, and every U.S. state may change the result. The product should launch in one jurisdiction with a narrow consent model, not claim global legality.

### Liability and social legitimacy

A disclosure, consent receipt, visible recording indicator, revocation mechanism, and export/delete control are product requirements. They are not a liability shield. Maintain a decision ledger, incident response plan, vendor indemnity/limitations review, insurance analysis, and a process for affected non-users to request deletion or stop collection where legally required.

## F. E911 and emergency-trigger feasibility

### Trigger policy

The preserved rule is correct:

- passive audio/video may never independently trigger emergency response;
- emergency action may follow only an explicit configured phrase, dedicated hardware panic button, verified manual command, or separately validated crash-detection pathway;
- no property camera “verified break-in” path to 911 in v1;
- voice clone is never used for an undisclosed outbound emergency call.

The phrase is an intent signal, not reliable identity proof. A high-consequence trigger should record trigger type, device identity, time, location source/confidence, configuration version, and cancellation/acknowledgment state. Duress behavior, coercion, accessibility, accidental activation, and loss of the button require dedicated studies.

### Technical/operational questions

E911 is not merely “dial 911.” Verify, for the exact carrier/service/device/jurisdiction:

1. originating network and emergency-number routing;
2. registered versus dynamic location and dispatchable location requirements;
3. callback number and callback reachability;
4. PSAP acceptance of automated speech, silence, prerecorded messages, or streamed media;
5. handoff from automated audio to a dispatcher;
6. caller-ID and address validation;
7. operation during roaming, lock screen, SIM/service loss, airplane mode, battery loss, and network partition;
8. local test-call authorization, scheduling, fees, and logging;
9. retention and disclosure of call recordings and sensor evidence;
10. false-call, missed-call, product-liability, and emergency-communications obligations.

FCC rules address 911-capable services and location obligations, including dispatchable-location requirements in relevant contexts; the exact rule depends on service type. [Verified fact, 2019 FCC order](https://docs.fcc.gov/public/attachments/FCC-19-76A1.pdf)

911.gov says test calls should be scheduled through the local 911 center’s non-emergency number and warns not to call 911 to obtain that number. [Verified fact, current guidance accessed 2026-08-13](https://www.911.gov/calling-911/frequently-asked-questions/)

Twilio documents emergency calling with registered addresses and U.S. E911/Basic 911 behavior, and separately warns that live emergency tests must be sparse and may require local scheduling; its documented 933 test path and script are the appropriate starting point for a vendor proof-of-concept. [Verified fact, current vendor documentation accessed 2026-08-13](https://static0.twilio.com/docs/voice/tutorials/emergency-calling-for-programmable-voice)

**Safe test method:** use simulation, a mocked PSAP, Twilio 933 or vendor-approved test facilities, local non-emergency coordination, written authorization, an approved script, a test account/number, and a rollback plan. Never place an unscheduled live 911 call for experimentation. A real PSAP drill requires written agreement with the PSAP/emergency communications center, carrier/vendor coordination, defined test windows, unmistakable “test” disclosure, and a safety observer.

### Go/no-go

Go for trigger simulation and local alarm/contact notification. No-go for live E911 product claims until an emergency-communications expert, qualified counsel, carrier/vendor, target PSAP, security reviewer, and safety reviewer sign a jurisdiction-specific safety case. No universal numerical gate is justified yet.

## G. Threat model and abuse cases

| Asset | Threat/abuse case | Impact | Required controls |
|---|---|---|---|
| Voice clone | Stolen samples used to impersonate owner or authorize action | Fraud, coercion, reputational harm | Distinct outbound voice; disclosure; key isolation; no voice-only irreversible authorization; abuse monitoring |
| Wake phrase | TV/replay/synthetic audio triggers action | Unauthorized message or emergency event | Local intent verification, challenge/confirmation, rate limit, non-voice factor |
| Panic button | Lost/stolen/spoofed BLE device | False or missed emergency | Authenticated pairing, secure firmware, revocation, press semantics, battery/last-seen, physical recovery |
| Memory | Coworker/email/webpage poisons preferences or recipient data | Wrong action, privacy leak | Untrusted-source labeling, no direct policy mutation, review queue, provenance, rollback |
| Tool connector | OAuth theft, prompt injection, overbroad scope | Account takeover/data exfiltration | Least privilege, token vault, per-action approval, allowlists, expiry, audit, separate test tenants |
| Camera/audio | Bystander, child, protected conversation captured | Privacy, privilege, statutory liability | Hardware indicators, consent modes, zones, minimization, local processing, deletion proof |
| Location | GPS spoofing, stale address, indoor error | Wrong emergency response | Multi-source location, confidence, stale-data disclosure, fail closed, dispatcher verbal confirmation |
| Agent policy | Prompt injection from email/web/message | Unauthorized action | Treat external content as data, policy engine outside model, typed tools, sandbox, confirmation |
| Device/account | Theft, malware, session hijack | Full Twin compromise | OS security, MFA/passkey, encrypted storage, remote revoke, recovery, anomaly alerts |
| Availability | Cloud/network/power outage | Missed proposal or emergency | Offline bounded operation, explicit degraded state, no false assurance, manual fallback |

Red-team every release for replayed/synthetic voice, coercion, stolen button, BLE takeover, GPS/timestamp manipulation, camera substitution, prompt injection, cross-profile retrieval, deletion residue, recipient confusion, duplicate sends, partial connector failure, and social engineering.

## H. Recommended product scope for v1

**Include:** one owner, one primary device platform, one jurisdiction, local wake word/intent capture, explicit on/off/sleep modes, structured memory, source attribution, daily review, Twin/Assistant isolation, Assistant drafts, test email/calendar connectors, visible AI disclosure, export/delete, audit log, and a kill switch.

**Exclude:** passive emergency classification, face recognition, emotion inference, hidden recording, undisclosed voice-clone communication, autonomous property-to-911 action, financial purchases, iMessage/Mac relay assumptions, multi-user/multi-Twin negotiation, medical advice, and live E911.

The first commercial workflow should be a frequent, low-consequence, reversible workflow such as “summarize approved messages and draft a response” or “calendar conflict summary and proposed reply.” Emergency response may be a later research track, but it should not be the v1 growth wedge because it requires public-safety operations and creates high consequence before product-market evidence.

## I. Revised phased roadmap

### Phase 0 — governance and scope

Deliver product charter, jurisdiction choice, data-flow map, prohibited-action list, consent UX, retention schedule, threat model, connector register, and legal/PSAP interview plan. **Gate:** no unresolved critical privacy, safety, or legal blocker for the selected v1 workflow.

### Phase 1 — offline Twin/Assistant foundation

Implement profile isolation, consented corpus, provenance memory, correction UI, export/delete, and offline evaluations. No external actions. **Gate:** zero critical cross-profile/tool leaks in the release corpus; high-sensitivity answers must show source/uncertainty; measure—not assume—review burden.

### Phase 2 — sandboxed Assistant communications

Use fake mail/SMS/calendar servers and test OAuth tenants. Draft, preview, approve, execute, receipt, retry, and rollback. **Gate:** zero unauthorized sends in automated and adversarial tests; recipient/date/attachment behavior independently reviewed; disclosure policy enforced.

### Phase 3 — local perception/property alerts

Use staged consented scenes and licensed/public datasets. Alert only; no emergency dispatch or physical actuation. **Gate:** environment-stratified precision/recall and alert burden reported with confidence intervals; privacy/deletion tests pass.

### Phase 4 — bounded proactive assistance

Allow only reversible, allowlisted actions in selected domains. **Gate:** longitudinal user study demonstrates calibrated trust, manageable interruption, safe abstention, and recovery from connector/model failure.

### Phase 5 — explicit trigger research

Test phrase/button/manual-command reliability in simulation and approved facilities. Build no live E911 claim. **Gate:** authenticated trigger, logging, rate limits, cancellation, accessibility, coercion analysis, security review, and emergency-communications consultation.

### Phase 6 — crash pathway safety case

Separate from the general Twin. Acquire representative crash/non-crash exposure data, validate sensor coverage and location, conduct independent human-factors and safety review, and obtain insurer/product counsel input. **Gate:** empirically justified operating point, confidence intervals, subgroup/environment analysis, and approved failure-response plan.

### Phase 7 — jurisdiction-specific emergency pilot

Only after written carrier/vendor/PSAP authorization and counsel review. Use controlled drills and test facilities before any carefully authorized live pilot. **Gate:** operational acceptance, incident plan, dispatcher handoff evidence, and no unresolved critical finding.

## J. Benchmark and evaluation framework

Every phase must publish: dataset card, consent record, scenario taxonomy, model/device/firmware versions, test harness, raw counts, confidence intervals, failure examples, red-team results, limitations, and go/revise/stop decision.

| Area | Measure | Method |
|---|---|---|
| Memory | source accuracy, temporal accuracy, contradiction handling, abstention, deletion residue | held-out owner-approved cases plus adversarial poison cases |
| Twin mode | familiarity, warmth, context fit, unwanted invention, mode recognition | blinded raters who know the owner; owner control survey |
| Assistant mode | clarity, softness, directness, disclosure, private-data leakage | recipient-context rubric and red-team corpus |
| Speech | command error, WER, false activation, missed activation, latency | hours-by-condition exposure matrix; replay and synthetic-voice attacks |
| TTS | intelligibility, pronunciation, interruption, disclosure | device/network matrix and human ratings |
| Camera | per-event precision/recall, occlusion, subgroup/environment performance | staged consented scenes plus licensed datasets |
| BLE | authenticated event delivery, range/latency, battery failure, replay rejection | hardware-in-loop and penetration tests |
| Actions | task success, recipient/date/attachment correctness, duplicate/unauthorized send | deterministic mocks, fault injection, red team |
| Trust | calibrated reliance, over-reliance, under-reliance, confidence understanding | controlled study with known errors and recovery tasks |
| Privacy | collection minimization, access logs, retention/deletion/export correctness | data-flow inspection, synthetic bystander requests, deletion verification |
| Security | exploitability, impact, detection, remediation time | threat-model-driven penetration/red-team program |
| Emergency | trigger sensitivity/specificity, false activations per exposure, location accuracy, cancellation, handoff | simulation/approved drills; no unscheduled live 911 calls |

### Quantitative criteria

Do not use the originating 80%, 90%, 95%, 0.1%, or “per 100,000 hours” values as established thresholds. NIST says metric selection and thresholds require contextual human judgment. [Verified fact, 2023, NIST AI RMF](https://nvlpubs.nist.gov/nistpubs/ai/nist.ai.100-1.pdf)

Use these initial **measurement rules**, not invented performance targets:

- Critical violations (unauthorized emergency action, undisclosed voice impersonation, cross-user/private-memory leakage, unauthorized external send): **zero tolerated in release tests**, with the test corpus and confidence limits reported.
- Release-critical recipient/address/attachment fields: target and threshold must be set from a representative risk analysis; one failure in a small suite cannot prove a production rate.
- False activation and missed activation: report events per monitored hour/device condition, sensitivity/specificity, confidence intervals, and consequences—not a single percentage.
- Human studies: preregister task definitions, sample size/power rationale, inclusion criteria, subgroup analysis, compensation, and stopping rules.
- Latency/cost/availability: report distributions (median, p95/p99), hardware/network conditions, and degraded-mode behavior.

## K. Required datasets, scenarios, red-team tests, and human studies

**Datasets:** owner-consented writing and correction corpus; synthetic/private-memory boundary cases; diverse speech/noise/whisper/replay samples; camera scenes by lighting/weather/occlusion; BLE fault traces; calendar/email/message injection corpus; crash/non-crash sensor data obtained with lawful licenses and safety review; location-error traces; connector outage/duplicate/retry traces.

**Scenario matrix:** home/vehicle/work/public; adults/children/bystanders; disability/accessibility; multiple speakers; protected conversations; conflicting preferences; new recipient; ambiguous dates/time zones; revoked OAuth; offline operation; stolen device; coercion; false alarm; missed alarm; user unavailable; model refusal; partial action completion.

**Human studies:** owner longitudinal diary; household/bystander consent study; recipient disclosure/trust study; accessibility study; dispatcher/PSAP tabletop with professionals; security red-team; privacy counsel review; HCI study measuring mental model and calibrated reliance after deliberate failures. Do not recruit dispatchers or call centers for unsanctioned live tests.

## L. Dependencies, open questions, and blockers

- launch jurisdiction and responsible legal counsel;
- consent model for household, workplace, vehicle, public, and protected contexts;
- primary device/OS and background microphone/camera/BLE permissions;
- model/provider and offline fallback, with no vendor training on private data unless explicitly authorized;
- connector terms, OAuth review, rate limits, test tenants, revocation, and exit plan;
- camera/button hardware security and update ownership;
- emergency communications partner, carrier path, PSAP acceptance, and location method;
- product liability/insurance position;
- data export format and deletion verification across vendors and derived artifacts;
- whether a user-facing voice clone provides enough value to justify biometric and trust risk;
- whether the commercial buyer values Assistant drafting enough without high-consequence autonomy.

## M. Go/no-go recommendations

- **Go:** offline memory/provenance, Twin/Assistant separation, review/correction, sandboxed drafts, explicit disclosure, export/delete, local alerts.
- **Conditional go:** calendar/email actions after test-tenant, least-privilege, allowlist, approval, idempotency, and security gates.
- **Research-only:** camera/property anomaly alerts, crash detection, panic phrase/button reliability, emergency contact notification.
- **No-go for v1:** passive emergency inference, face recognition, emotion inference, hidden recording, autonomous property-to-911, undisclosed user voice-clone calls, voice-only irreversible authorization, live video-to-PSAP claims, and live E911 testing without written authorization.
- **Potential later go:** jurisdiction-specific emergency pathway only after a separately reviewed safety case and operational acceptance. This remains an inference/recommendation, not a legal determination.

## N. Prioritized research plan

### First 30 days

Freeze v1 scope and prohibited behaviors; select one jurisdiction and device platform; create data-flow/consent/retention maps; build the threat model and requirements matrix; interview household/affected parties; obtain counsel and PSAP expert input; create synthetic memory/action corpora; implement profile isolation and sandbox connectors; verify vendor terms; do not begin live E911.

### First 90 days

Run Phase 1 offline evaluation and a small longitudinal HCI study; run Phase 2 test-tenant communication suite; complete security architecture and privacy review; publish benchmark dashboard and failure register; measure user review burden and trust calibration; decide whether the Assistant workflow has enough value for a private pilot.

### First 12 months

Operate a narrow private pilot with observation/proposal/reversible actions; complete independent penetration testing and deletion/export audit; run diverse speech/camera/BLE reliability studies; decide whether crash detection merits a separate safety program; establish vendor exit plans; conduct authorized emergency tabletop/test-facility work; make no commercial E911 claim until PSAP/carrier/legal evidence is complete.

## O. Continued research findings

The second research pass adds three important corrections.

### Crash detection is a mature adjacent safety domain, not a simple phone feature

NHTSA describes Automatic Crash Notification and Advanced Automatic Crash Notification as systems that use crash sensors, cellular communication, location, and sometimes injury-prediction data to notify a PSAP or telematics provider. Its 2019 report also describes the need for procedures to test AACN systems. [Verified fact, 2019, NHTSA](https://rosap.ntl.bts.gov/view/dot/40997) This supports researching a crash pathway, but it does not validate a Twin implementation or the originating document’s numerical error targets.

The EU’s regulated 112-based eCall model is especially instructive: it is vehicle-integrated, type-approved, has defined manual and automatic activation, sends a minimum data set, and includes fallback requirements for third-party systems. [Verified fact, 2015 regulation/current EU guidance](https://eur-lex.europa.eu/eli/reg/2015/758/oj/eng?uri=CELEX%3A32015R0758) **Inference:** a phone/camera/BLE Twin should not represent itself as equivalent to certified vehicle eCall without comparable hardware, data, testing, routing, and operational acceptance.

### Cybersecurity must include the ecosystem and lifecycle

NIST CSF 2.0 is a risk-management taxonomy organized around governance and cybersecurity outcomes, not a product checklist. [Verified fact, 2024-02-26, NIST](https://www.nist.gov/publications/nist-cybersecurity-framework-csf-20) NIST’s IoT guidance emphasizes that risk cannot be solved inside the device alone; the device operates in an ecosystem of people, cloud services, networks, and other devices. [Verified fact, current guidance accessed 2026-08-13, NIST](https://pages.nist.gov/IoT-Device-Cybersecurity-Requirement-Catalogs/nontechnical/manufacturer/introduction/)

**Recommendation:** the button, camera, phone, cloud, connector account, model provider, update channel, and emergency partner must each have an owner, security baseline, support/end-of-life commitment, revocation path, and incident-response contact. CISA’s 911 cybersecurity guidance reinforces that emergency communications require stable, safe, resilient communications and coordinated cyber risk assessment. [Verified fact, 2024, CISA](https://www.cisa.gov/sites/default/files/2024-10/24_0723_s-n_two-things_911-cyber-resources-guide-r2_508C_ES.pdf)

### Emergency data interoperability is not the same as arbitrary media streaming

The National 911 Program’s NG911 standards review identifies standards work involving emergency caller location and communications interoperability. [Verified fact, 2022, National 911 Program](https://www.911.gov/assets/NG911_Standards_Identification_and_Analysis_August-2022_FINAL-1667326287.pdf) **Inference:** the proposed “stream button-camera video to the dispatcher” behavior must be treated as an unproven integration requirement. A compliant product should first deliver a clear voice call, callback identity, and location under the target PSAP’s accepted interface; additional media requires explicit PSAP/carrier acceptance and a tested fallback.

## P. Assisted-living appliance direction

The proposed next research direction is materially different from selling a conventional application. Twin could be studied as an owner-installed appliance: a self-contained local computer and storage unit connected to the home or office network, configured through Windows, Linux, macOS, Android, or Apple clients. Optional cellular connectivity through a physical SIM or eSIM and a battery-backed operating mode could improve continuity during ordinary internet, router, or power interruptions.

This is a useful product hypothesis for elderly, medically restricted, disabled, or otherwise at-risk users, but it changes the safety and consent model. The buyer may be a family member while the person being observed is someone else; the person receiving alerts may not be the person who can configure or maintain the device; and a missed or false alert can have more serious consequences than a failed assistant draft. The elderly-care profile therefore requires its own evidence and release gate rather than being treated as a normal camera or smart-home integration.

### Proposed bounded capability

Research a local-first monitoring and communication hub that can, only with explicit authorization:

- receive accelerometer or motion evidence from a phone, wearable, approved button, or other hardware;
- combine that signal with approved camera, microphone/speaker, door, motion, temperature, appliance-state, and other smart-home telemetry;
- provide two-way voice interaction and accessible status/consent controls;
- notify an approved caregiver when a configured event or meaningful routine deviation is detected;
- continue limited local observation and queue non-urgent notifications during an outage, while clearly exposing degraded state;
- monitor smart locks and security systems read-only, with no unlocking, arming, disarming, or other physical control in this research scope.

Example: if a user’s approved routine usually includes getting up, preparing coffee, checking email, and watching a view by defined times, the system may report that the expected activity has not been observed and list the evidence and uncertainty. It must not state that the person fell, is medically unwell, or needs emergency services unless a separately authorized and validated pathway supports that conclusion. Routine models must account for travel, appointments, changed habits, camera occlusion, device removal, guests, sleep, and sensor/network failure.

### Hardware and availability questions

The appliance concept requires research into secure boot and storage encryption, local model and database capacity, thermal behavior, replaceable battery/service life, safe charging, battery-health reporting, cellular activation and roaming, SIM/eSIM ownership and transfer, antenna placement, Wi-Fi fallback, clock/timestamp integrity, automatic updates, rollback, remote revocation, physical tamper/theft recovery, and end-of-support handling. “Up to six hours” is a design target to test, not an availability claim. Measure uptime by operating condition, workload, battery age, cellular signal, network loss, and recovery time; report false assurance explicitly.

The device should have a physical privacy state for cameras and microphones, visible indicators that cannot be disabled by software alone where practical, a clearly accessible local shutdown path, and a mobile/desktop setup flow that does not require the at-risk user to manage complex credentials. Accessibility testing should include hearing, vision, speech, mobility, cognition, language, and caregiver-assisted setup needs.

### Caregiver, household, and medical boundaries

Define separate roles for the observed person, primary caregiver, secondary recipients, installer, clinician, and device administrator. Each role needs least-privilege access, an audit trail, revocation, and a recovery path. Consent must cover the resident, household members, visitors, workers, children, and recipients; a family member’s purchase cannot substitute automatically for the resident’s consent or an applicable legal basis.

The product should be framed initially as safety-oriented observation and communication support, not diagnosis, treatment, a certified fall detector, a home-health service, or a substitute for personal care. Research questions include whether a sensor event is a fall signal or simply dropped/removed hardware; whether the user can cancel an alert; how a caregiver acknowledges and escalates; what happens when nobody responds; and how the system avoids turning ordinary privacy or behavioral variation into surveillance.

### Research gate

Proceed only with simulated alerts, local caregiver notifications, and read-only smart-home telemetry until the following are evidenced: consent and accessibility comprehension; condition-stratified fall/routine-change performance; false-alert burden; outage and battery behavior; secure device and cellular lifecycle; deletion/export across local and synced copies; caregiver response and escalation studies; and a jurisdiction-specific privacy, product-liability, and medical-device review. Passive audio/video must not independently trigger emergency response, and no notification may imply medical certainty.

## Q. Source map and provenance

The following are the primary/authoritative sources used for the principal claims above. Dates are publication/update dates where the source provides them; “accessed 2026-08-13” means the current page was checked on that date.

1. [NIST AI RMF 1.0](https://www.nist.gov/itl/ai-risk-management-framework) — 2023-01-26; voluntary risk-management framework; verified fact.
2. [NIST AI RMF 1.0 PDF](https://nvlpubs.nist.gov/nistpubs/ai/nist.ai.100-1.pdf) — 2023; trustworthiness and contextual metrics; verified fact.
3. [NIST Human-AI Interaction appendix](https://airc.nist.gov/airmf-resources/airmf/appendices/app-c-ai-risk-management-and-human-ai-interaction/) — 2023; roles/oversight; verified fact.
4. [NIST SP 800-63-4](https://pages.nist.gov/800-63-4/sp800-63b.html) — 2025-07; biometric/PAD and voice-authentication guidance; verified fact, authentication-specific scope.
5. [Bluetooth Security and Privacy Best Practices](https://www.bluetooth.com/download/bluetooth-security-and-privacy-best-practices-guide/) — 2020-03-10; secure Bluetooth guidance; verified fact, not a device certification.
6. [FCC AI voice Declaratory Ruling statement](https://docs.fcc.gov/public/attachments/FCC-24-17A1.pdf) — 2024-02-08; AI voices within TCPA artificial/prerecorded voice rules; verified fact, call/context limits apply.
7. [FCC AI robocall disclosure notice](https://docs.fcc.gov/public/attachments/DOC-404036A1.pdf) — 2024-07-17; disclosure/identification discussion; verified fact, rulemaking context must be checked.
8. [FCC 911 location order](https://docs.fcc.gov/public/attachments/FCC-19-76A1.pdf) — 2019; dispatchable-location requirements in covered services; verified fact, service-specific.
9. [911.gov FAQ](https://www.911.gov/calling-911/frequently-asked-questions/) — current page accessed 2026-08-13; scheduled test calls; verified fact.
10. [Twilio Emergency Calling](https://static0.twilio.com/docs/voice/tutorials/emergency-calling-for-programmable-voice) — current vendor documentation accessed 2026-08-13; address registration, routing, 933/testing caveats; verified vendor claim, not independent validation.
11. [California Penal Code §632](https://leginfo.legislature.ca.gov/faces/codes_displaySection.xhtml?lawCode=PEN&sectionNum=632) — current code accessed 2026-08-13; confidential communications; verified fact, fact-specific.
12. [Illinois eavesdropping statute](https://www.ilga.gov/legislation/ILCS/details?ActID=1876&ActName=Criminal+Code+of+2012.&ChapAct=720+ILCS+5%2F&Chapter=CRIMINAL+OFFENSES&ChapterID=53&MajorTopic=RIGHTS+%26+REMEDIES&SeqEnd=35399999&SeqStart=34200000) — current code accessed 2026-08-13; consent/private conversation provisions; verified fact, fact-specific.
13. [Illinois BIPA definitions](https://www.ilga.gov/legislation/ILCS/fulltext?DocName=074000140K10) — current code accessed 2026-08-13; voiceprint definition; verified fact.
14. [EU GDPR Articles 4/9](https://eur-lex.europa.eu/eli/reg/2016/679/art_4/par_1/oj) — 2016-05-04; biometric data and special categories; verified fact, jurisdictional scope EU/EEA.
15. [EU AI Act, Regulation 2024/1689](https://eur-lex.europa.eu/eli/reg/2024/1689/) — 2024-06-13 / OJ 2024-07-12; biometrics, emotion inference, AI/deepfake transparency; verified fact, applicability depends on role/use/date.
16. [FTC Alexa matter](https://www.ftc.gov/legal-library/browse/cases-proceedings/amazoncom-alexa-us-v-timeline-item-2023-05-31) — 2023-05-31; voice recordings, children, retention/deletion; verified enforcement action.
17. [FTC Ring/Alexa privacy guidance](https://www.ftc.gov/business-guidance/blog/2023/06/hey-alexa-what-are-you-doing-with-my-data) — 2023-06; collection, human access, training, security, retention; verified agency guidance/enforcement context.
18. [FTC Voice Cloning Challenge](https://consumer.ftc.gov/consumer-alerts/2023/11/announcing-ftcs-voice-cloning-challenge) — 2023-11-16; voice-clone capability and abuse risks; verified agency statement, not performance evidence.
19. [Apple Messages framework](https://developer.apple.com/documentation/messages) — current documentation accessed 2026-08-13; iMessage app/extension capabilities and limits; verified platform documentation.
20. [Google Calendar OAuth scopes](https://developers.google.com/workspace/calendar/api/auth) — current documentation accessed 2026-08-13; least-privilege scopes and app verification; verified platform documentation.
21. [Google Calendar quotas](https://developers.google.com/workspace/calendar/api/guides/quota) — current documentation accessed 2026-08-13; quotas, rate limits, test projects; verified platform documentation.
22. [Mercurio et al., CHI 2023](https://research.google/pubs/a-mixed-methods-approach-to-understanding-user-trust-after-voice-assistant-failures/) — 2023; 199 crowdsourced voice-assistant failures and trust effects; peer-reviewed research finding, not a Twin performance estimate.
23. [Zhan et al., ACM CHI 2024](https://doi.org/10.1145/3637339) — 2024-04-26; survey of 300 voice-assistant users and trust factors; peer-reviewed research finding, context-specific.
24. [Huang et al., AAAI Mem-PAL](https://ojs.aaai.org/index.php/AAAI/article/view/40385) — 2026-03-14; personalized long-term dialogue benchmark/memory research; peer-reviewed research finding, not production validation.
25. [NHTSA Advanced Automatic Collision Notification Research Report](https://rosap.ntl.bts.gov/view/dot/40997) — 2019-05-01; ACN/AACN architecture, injury prediction, PSAP/TSP communication, and testing considerations; verified government research, not Twin validation.
26. [EU Regulation 2015/758 on 112 eCall](https://eur-lex.europa.eu/eli/reg/2015/758/oj/eng?uri=CELEX%3A32015R0758) — 2015-05-06 / OJ 2015-05-19; vehicle type-approval, automatic/manual activation, minimum data set, and fallback requirements; verified regulation, EU-specific.
27. [NIST Cybersecurity Framework 2.0](https://www.nist.gov/publications/nist-cybersecurity-framework-csf-20) — 2024-02-26; governance and cybersecurity outcome framework; verified guidance, voluntary and risk-based.
28. [NIST IoT cybersecurity catalog introduction](https://pages.nist.gov/IoT-Device-Cybersecurity-Requirement-Catalogs/nontechnical/manufacturer/introduction/) — current guidance accessed 2026-08-13; ecosystem/lifecycle/customer responsibilities; verified guidance.
29. [CISA 911 cybersecurity resources guide](https://www.cisa.gov/sites/default/files/2024-10/24_0723_s-n_two-things_911-cyber-resources-guide-r2_508C_ES.pdf) — 2024-10; PSAP/ECC cyber resilience guidance; verified government guidance.
30. [National 911 Program NG911 standards review](https://www.911.gov/assets/NG911_Standards_Identification_and_Analysis_August-2022_FINAL-1667326287.pdf) — 2022-08; NG911 standards and location/interoperability review; verified government analysis.

## Final capability decision table

| Capability | Value | Technical risk | Legal/safety risk | Evidence required | Recommended phase | Go/no-go status |
|---|---|---|---|---|---|---|
| User-facing Twin conversation | High | Medium | Medium | mode recognition, memory provenance, user-control study | 1 | Go offline/L0 |
| External Assistant drafting | High | Medium | Medium | sandbox task suite, disclosure, recipient correctness, injection red team | 2 | Go conditionally |
| Autonomous external sending | Medium/high | High | High | zero unauthorized release findings, allowlists, approval/undo, legal review | 4 | No v1; later conditional |
| Voice clone to owner | Medium | Medium | Medium | consent, spoofing, disclosure, accessibility, retention/deletion | 1 | Go only user-facing |
| Voice clone outbound call | Unclear | High | High | recipient consent, TCPA/state/platform/legal review, anti-impersonation controls | Later | No undisclosed use |
| Synthetic Assistant voice call | Medium | High | High | disclosure, call consent, carrier/platform and legal review | Later | Research only |
| Always-on ambient audio | Unclear | High | Very high | context consent, hardware indicators, minimization, deletion, bystander study | Later | No v1 |
| Camera/property alerts | Medium | High | High | staged scenes, privacy review, false-alert burden, security audit | 3 | Alert-only conditional |
| Face recognition/emotion inference | Low v1 | High | Very high | jurisdiction-specific rights/AI-law analysis and strong necessity case | Not planned | No-go |
| BLE panic button | High potential | Medium/high | High | authenticated pairing, loss/spoof tests, trigger UX, approved emergency protocol | 5 | Simulation only |
| Explicit voice phrase | High potential | High | High | replay/coercion/noise tests, non-voice confirmation, policy review | 5 | Simulation only |
| Crash detection | Potentially high | Very high | Very high | representative exposure data, independent safety case, location/cancellation evidence | 6 | No-go until validated |
| Passive audio/video emergency trigger | Low/negative | High | Extreme | none can override preserved constraint | Never | Permanent no-go |
| Property-to-911 automation | Unclear | Very high | Extreme | PSAP/legal/safety case and explicit authorization model | Later/possibly never | No-go v1 |
| Live E911 | Potentially high | Very high | Extreme | carrier, PSAP, legal, operational, security, authorized drill evidence | 7 | No-go currently |
| Export/delete | High trust value | Medium | High | vendor deletion receipts, derived-data audit, restore/backup tests | 1 | Required before pilot |
| Multi-user/multi-Twin | Medium later | High | High | consent graph, namespace isolation, household studies | Later | Defer |
