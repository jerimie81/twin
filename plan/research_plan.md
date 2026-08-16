)
      1 +# Twin: Evidence-Grounded Feasibility, Safety, and Product Research Report
      2 +
      3 +**Status:** research report, not legal advice or a safety case
      4 +**Research date:** 2026-08-13
      5 +**Originating documents reviewed:** `design_challenges.md`, `minimax-twin_V1.chat`, `original_thought.chat`, and `twin_research.txt`
      6 +**Important limitation:** the originating documents are treated as hypotheses and design intent. Their claims, metrics, architecture choices, and legal assumpt
         ions are not validation.
      7 +
      8 +## A. Executive summary
      9 +
     10 +Twin is technically feasible as a bounded, user-owned assistant that combines consented memory, speech input/output, a two-profile interaction model, and sandb
         oxed digital actions. It is not presently justified as an always-on surveillance system, an autonomous emergency judge, a voice-impersonation service, or a gen
         eral-purpose physical-world controller.
     11 +
     12 +The most viable v1 is a single-user, local-first assistant with:
     13 +
     14 +- an explicit **Twin** mode for the owner: familiar, warm, personalized, and low-consequence;
     15 +- a separate **Assistant** mode for external communication: clearly AI, softer, direct, logical, professional, and configurable;
     16 +- consented, source-attributed memory with review, correction, export, and deletion;
     17 +- draft-first email/calendar/message workflows using test accounts and allowlists;
     18 +- explicit disclosure in outbound communication and no undisclosed user voice clone;
     19 +- no passive audio/video emergency inference;
     20 +- no live E911 deployment until carrier/PSAP, legal, safety, security, and operational evidence exists.
     21 +
     22 +This is a recommendation, not a verified market fact. It follows from the risk asymmetry: a wrong draft is recoverable; an unauthorized message, surveillance r
         ecording, false emergency call, or missed emergency can cause irreversible harm. NIST’s AI Risk Management Framework treats validity, reliability, safety, secu
         rity, accountability, transparency, privacy, and fairness as socio-technical properties that must be evaluated in context; it does not supply universal pass th
         resholds. [Verified fact, 2023, NIST AI RMF 1.0](https://www.nist.gov/itl/ai-risk-management-framework)
     23 +
     24 +The originating documents get the central product insight right: the system must earn autonomy through evidence. They do not yet establish that the proposed se
         nsing, memory, personality, voice, API, emergency, or legal pathways work.
     25 +
     26 +## B. What the current design gets right
     27 +
     28 +1. **Mode separation.** Separating the owner-facing Twin from the external Assistant is a sound safety and HCI boundary. It reduces leakage of private jokes, m
         emories, and voice identity into external actions. This is a recommendation supported by the risk of anthropomorphic over-trust and impersonation; it is not a
         measured result for this product.
     29 +
     30 +2. **No undisclosed voice-clone calls.** This is the correct default. The FCC has held that AI-generated voices fall within the TCPA’s artificial/prerecorded-v
         oice rules for covered calls, and its rules require identification/disclosure information in relevant artificial/prerecorded voice messages. [Verified fact, 20
         24, FCC](https://docs.fcc.gov/public/attachments/FCC-24-17A1.pdf) A product may face additional state, consent, fraud, contract, platform, and recipient-contex
         t constraints.
     31 +
     32 +3. **No passive emergency inference.** Removing “raised voices + keywords = silent 911” is essential. Passive audio/video is ambiguous, spoofable, privacy-inva
         sive, and vulnerable to false dispatch. The product constraint is a safety requirement, not a claim that explicit triggers are automatically safe.
     33 +
     34 +4. **Default observe/propose/wait behavior.** Reversibility, previews, approvals, audit trails, and graceful degradation are appropriate design principles. NIS
         T specifically recommends defining human roles and oversight and measuring risks across the lifecycle. [Verified fact, 2023, NIST](https://airc.nist.gov/airmf-
         resources/airmf/appendices/app-c-ai-risk-management-and-human-ai-interaction/)
     35 +
     36 +5. **Daily review as a first-class control.** User correction is necessary to distinguish an approved preference from an accidental observation, inference, or
         poisoned memory. Whether users will sustain the habit is an open HCI question.
     37 +
     38 +6. **Phase gates.** The proposed roadmap correctly recognizes that capability should not imply authorization. The gates need operational definitions, confidenc
         e intervals, exposure denominators, subgroup analysis, and a blocking policy for critical failures.
     39 +
     40 +## C. Unsupported assumptions and contradictions
     41 +
     42 +### Claims that must not be carried forward as facts
     43 +
     44 +| Originating claim or proposal | Assessment |
     45 +|---|---|
     46 +| “Every component is buildable today” | **Unsupported/incomplete.** Individual components exist, but end-to-end reliability, consent, platform permissions, em
         ergency operations, and liability are separate questions. |
     47 +| “On-device processing solves privacy” | **False as a general proposition.** It can reduce cloud exposure, but does not eliminate recording, inference, bystan
         der consent, household privacy, access control, deletion, or compelled-disclosure issues. The FTC’s Ring/Alexa actions show that collection, human access, rete
         ntion, training use, and deletion all matter. [Verified fact, 2023–2024, FTC](https://www.ftc.gov/business-guidance/blog/2023/06/hey-alexa-what-are-you-doing-w
         ith-my-data) |
     48 +| “You can clone your own voice legally” | **Overbroad legal assumption.** Ownership/consent to create a clone does not resolve outbound-call consent, deceptio
         n, biometric/privacy, publicity, employment, platform, fraud, or recipient issues. |
     49 +| “Voice biometric lock” authorizes emergency action | **Unsafe assumption.** Voice can be replayed, synthesized, overheard, distorted, coerced, or misrecogniz
         ed. NIST’s current digital identity guidance says voice comparison shall not be used as a biometric authenticator in the referenced authentication context. [Ve
         rified fact, 2025, NIST SP 800-63-4](https://pages.nist.gov/800-63-4/sp800-63b.html) |
     50 +| “A Bluetooth button cannot be remotely attacked” | **False.** Pairing, firmware, radio, mobile OS, account, and physical-loss attacks remain. Bluetooth SIG r
         ecommends secure configuration and Secure Connections; the guide is guidance, not proof of a particular device’s security. [Verified fact, 2020, Bluetooth SIG]
         (https://www.bluetooth.com/download/bluetooth-security-and-privacy-best-practices-guide/) |
     51 +| “Crash false-positive target <0.1%” or “airbag-equivalent <1 per 100,000 hours” | **Invented/unjustified metric in the design record.** No dataset, exposure,
          definition, confidence interval, product comparator, or deployment conditions are supplied. Replace with a study-derived operating point. |
     52 +| “Twilio E911 is unacceptable because it is VoIP” | **Incorrectly categorical.** Twilio documents U.S./Canadian Basic 911/E911 routes, registered emergency ad
         dresses, MSAG validation, callback/webhook requirements, and test-number/controlled-call procedures. That does not make it suitable for Twin, nor does it estab
         lish mobile E911 equivalence. [Verified fact, current vendor documentation accessed 2026-08-13, Twilio](https://static0.twilio.com/docs/voice/tutorials/emergen
         cy-calling-for-programmable-voice) |
     53 +| “Live video streaming to a dispatcher” | **Unverified operational assumption.** A call path, PSAP interface, audio handoff, location delivery, recording poli
         cy, and dispatcher capability must each be proven with the target jurisdiction. |
     54 +| “Verified property break-in can call 911” | **Not allowed by the preserved constraint without further safety case.** Property analytics are not a substitute
         for explicit emergency authorization; retain alert/contact workflows only in v1. |
     55 +| “Two-party consent applies in Illinois, Florida, California, and most Europe” | **Too broad.** Recording law depends on communication, expectation of privacy
         , parties, location, device, exceptions, and conflict-of-law rules. California Penal Code §632 and Illinois §§14-1/14-2 are primary examples; counsel must map
         the actual deployment. [Verified fact, California current code](https://leginfo.legislature.ca.gov/faces/codes_displaySection.xhtml?lawCode=PEN&sectionNum=632)
         , [Verified fact, Illinois current code](https://www.ilga.gov/legislation/ILCS/details?ActID=1876&ActName=Criminal+Code+of+2012.&ChapAct=720+ILCS+5%2F&Chapter=
         CRIMINAL+OFFENSES&ChapterID=53&MajorTopic=RIGHTS+%26+REMEDIES&SeqEnd=35399999&SeqStart=34200000) |
     56 +
     57 +### Contradictions to resolve
     58 +
     59 +- “Passive audio/video never triggers emergency response” conflicts with the proposed crash path unless crash detection is a separately specified, validated sa
         fety subsystem rather than a general model inference.
     60 +- “Explicit trigger only” conflicts with requiring voice biometrics. Use a phrase plus a non-voice possession/confirmation factor where feasible; treat the phr
         ase as an intent signal, not identity proof.
     61 +- “Never record sensitive spaces” conflicts with always-on microphones/cameras unless there are enforceable hardware privacy states, visible indicators, contex
         t rules, and verified deletion.
     62 +- “External Assistant is disclosed” conflicts with a configurable “never disclose” mode. The safe default should be disclosure; any reduction requires per-reci
         pient consent, policy review, and jurisdictional analysis.
     63 +- “User owns personality data” is a product promise, not a legal conclusion. Ownership, controller/processor roles, licenses, model-training use, vendor retent
         ion, export, deletion, and derived embeddings need contracts and technical enforcement.
     64 +
     65 +## D. Technical architecture assessment
     66 +
     67 +### Recommended architecture
     68 +
     69 +Use a policy-enforced state machine, not an unconstrained agent loop:
     70 +
     71 +`input -> consent/context filter -> provenance store -> bounded interpretation -> memory proposal -> user review/policy gate -> draft/proposal -> explicit appr
         oval -> connector executor -> receipt/audit -> correction`
     72 +
     73 +Keep these planes separate:
     74 +
     75 +1. **Sensor plane:** local wake-word/intent capture, camera/sensor adapters, timestamps, health status, ephemeral buffers.
     76 +2. **Evidence plane:** immutable event provenance, consent state, source confidence, retention deadline, and deletion status.
     77 +3. **Memory plane:** working, episodic, and semantic records; every durable item has source, subject, scope, confidence, expiry, and correction history.
     78 +4. **Profile plane:** Twin and Assistant are distinct namespaces, prompts, retrieval filters, voices, tool permissions, and audit identities.
     79 +5. **Policy plane:** capability, recipient, jurisdiction, consent, sensitivity, rate, approval, and emergency restrictions.
     80 +6. **Action plane:** idempotent connectors with dry-run, preview, allowlist, timeout, retry, rollback/compensation, and receipt.
     81 +7. **Evaluation plane:** versioned test cases, model/device/firmware versions, blinded ratings, red-team results, and release gates.
     82 +
     83 +### Personality and memory
     84 +
     85 +Start with structured preference records plus retrieval, not fine-tuning on raw private conversations. A durable fact should look like: subject, value, context
         , source references, confidence, last-confirmed time, expiry, access scope, and user decision. Contradictions should remain visible instead of being silently a
         veraged.
     86 +
     87 +Evaluate personality as contextual fit and user control—not “deception” or a human-versus-AI imitation contest. Test whether the user can tell which mode is ac
         tive, what data was used, and how to correct it. Recent work on long-term personalized dialogue proposes hierarchical memory and benchmarks, but it is research
          evidence rather than proof of production reliability. [Research finding, 2026, AAAI Mem-PAL](https://ojs.aaai.org/index.php/AAAI/article/view/40385)
     88 +
     89 +### Voice, camera, Bluetooth, and sensors
     90 +
     91 +- **Speech recognition:** test word error rate and command error by noise, distance, accent, whisper, stress, overlap, TV/audio replay, network loss, and devic
         e placement. Wake-word false activations need an exposure denominator such as hours of monitored audio, not “per day” without conditions.
     92 +- **TTS:** measure intelligibility, latency, interruption handling, disclosure, pronunciation of names/addresses, and behavior during degraded network conditio
         ns. Do not use the cloned voice for undisclosed external calls.
     93 +- **Voice authentication:** do not make it the sole gate for emergency or irreversible actions. Test replay, synthesis, coercion, shared speakers, false accept
         ance, false rejection, and demographic performance. Use a physical possession factor and/or manual confirmation for normal actions.
     94 +- **Camera:** quantify per-event precision/recall, occlusion, lighting, weather, camera motion, frame loss, timestamp integrity, and privacy masking. Face reco
         gnition and emotion inference are out of v1 scope.
     95 +- **Bluetooth button:** require authenticated pairing, encrypted transport, unique device identity, secure firmware update, battery/last-seen state, press-dura
         tion/debounce, physical-loss revocation, and offline behavior. A button event is a trigger signal, not proof that the user is safe or that a particular emergen
         cy exists.
     96 +- **Crash pathway:** treat as a dedicated product safety case with sensor provenance, vehicle/device coverage, crash and non-crash exposure data, cancellation
         behavior, location confidence, network/power failure handling, and independent review. No threshold can be selected from the current documents.
     97 +
     98 +### Reliability and graceful degradation
     99 +
    100 +Every user-visible capability must expose state: listening/offline/degraded, active mode, source, confidence class, pending approval, and last successful sync.
          Cloud failure must fail closed for external actions. Emergency research must not depend on a cloud LLM, live camera upload, or a single GPS reading.
    101 +
    102 +## E. Legal, privacy, consent, and liability analysis by jurisdiction
    103 +
    104 +This is issue-spotting, not legal advice. A launch needs counsel in each target jurisdiction and context.
    105 +
    106 +### United States federal
    107 +
    108 +- The TCPA and FCC rules apply to artificial/prerecorded voice calls; AI voice is not a general exemption. Prior express consent, identification, emergency-pur
         pose exceptions, opt-out, and call-purpose facts matter. [Verified fact, 2024, FCC](https://docs.fcc.gov/public/attachments/FCC-24-17A1.pdf)
    109 +- FTC enforcement shows that sensitive voice/video collection, retention, human review, training use, security, and deletion representations can create consume
         r-protection exposure. [Verified fact, 2023–2024, FTC](https://www.ftc.gov/business-guidance/blog/2023/06/hey-alexa-what-are-you-doing-with-my-data)
    110 +- COPPA issues arise if children’s voice/video or accounts are collected; the Alexa matter is a warning against indefinite retention and weak deletion practice
         s. [Verified fact, 2023, FTC/DOJ](https://www.ftc.gov/legal-library/browse/cases-proceedings/amazoncom-alexa-us-v-timeline-item-2023-05-31)
    111 +- HIPAA, FERPA, workplace rules, attorney-client privilege, religious confidentiality, state biometric/privacy laws, tort law, product liability, and recording
          statutes may apply depending on deployment and participants. Do not collect medical/legal/religious conversations by default.
    112 +
    113 +### California
    114 +
    115 +California Penal Code §632 prohibits intentionally recording a confidential communication without consent of all parties, subject to statutory details and exce
         ptions. The statute defines confidentiality by reasonable expectations, so “on-device” does not answer the question. [Verified fact, current code accessed 2026
         -08-13](https://leginfo.legislature.ca.gov/faces/codes_displaySection.xhtml?lawCode=PEN&sectionNum=632)
    116 +
    117 +California privacy compliance must separately assess personal information, sensitive personal information, voice recordings, precise geolocation, deletion/acce
         ss/correction, sale/share, service-provider contracts, minors, and notice. This report does not assume that a user’s consent authorizes collecting everyone els
         e’s data.
    118 +
    119 +### Illinois
    120 +
    121 +Illinois eavesdropping law addresses surreptitious recording/transmission of private conversations and generally requires consent of all parties in the statuto
         ry situations. Illinois BIPA defines a biometric identifier to include a voiceprint and regulates collection/use/disclosure/retention. [Verified fact, Illinois
          General Assembly](https://www.ilga.gov/legislation/ILCS/fulltext?DocName=074000140K10), [Verified fact, Illinois General Assembly](https://www.ilga.gov/legisl
         ation/ILCS/details?ActID=1876&ActName=Criminal+Code+of+2012.&ChapAct=720+ILCS+5%2F&Chapter=CRIMINAL+OFFENSES&ChapterID=53&MajorTopic=RIGHTS+%26+REMEDIES&SeqEnd
         =35399999&SeqStart=34200000)
    122 +
    123 +### Florida
    124 +
    125 +Florida’s Security of Communications Act is a jurisdiction-specific recording issue and should be reviewed against the current statute and facts of each conver
         sation. [Primary statute, current-code check required before launch](https://www.leg.state.fl.us/statutes/index.cfm?App_mode=Display_Statute&URL=0900-0999/0934
         /Sections/0934.03.html). Do not rely on a one-party/two-party label without counsel.
    126 +
    127 +### European Union/EEA
    128 +
    129 +GDPR defines biometric data as technically processed physical, physiological, or behavioral characteristics used to allow/confirm unique identification and res
         tricts special-category processing; consent must be specific, informed, affirmative, and purpose-linked. [Verified fact, 2016, EUR-Lex GDPR Articles 4 and 9](h
         ttps://eur-lex.europa.eu/eli/reg/2016/679/art_4/par_1/oj)
    130 +
    131 +The EU AI Act requires disclosure when people interact with AI in applicable contexts and requires disclosure for deepfake audio/video; it also identifies reli
         ability concerns with emotion inference and restricts/prohibits certain biometric/emotion uses, with scope depending on deployment and exemptions. [Verified fa
         ct, Regulation published 2024-07-12, EUR-Lex](https://eur-lex.europa.eu/eli/reg/2024/1689/)
    132 +
    133 +For an EU launch, conduct a DPIA where required, define controller/processor roles, data minimization, lawful basis, special-category analysis, international t
         ransfers, data-subject rights, child handling, retention, human oversight, and incident response. Face recognition, emotion inference, and ambient recording sh
         ould be excluded from v1.
    134 +
    135 +### UK and other jurisdictions
    136 +
    137 +The UK GDPR/Data Protection Act, Investigatory Powers and communications rules, biometric guidance, and local recording law require a separate analysis. Canada
         , Australia, and every U.S. state may change the result. The product should launch in one jurisdiction with a narrow consent model, not claim global legality.
    138 +
    139 +### Liability and social legitimacy
    140 +
    141 +A disclosure, consent receipt, visible recording indicator, revocation mechanism, and export/delete control are product requirements. They are not a liability
         shield. Maintain a decision ledger, incident response plan, vendor indemnity/limitations review, insurance analysis, and a process for affected non-users to re
         quest deletion or stop collection where legally required.
    142 +
    143 +## F. E911 and emergency-trigger feasibility
    144 +
    145 +### Trigger policy
    146 +
    147 +The preserved rule is correct:
    148 +
    149 +- passive audio/video may never independently trigger emergency response;
    150 +- emergency action may follow only an explicit configured phrase, dedicated hardware panic button, verified manual command, or separately validated crash-detec
         tion pathway;
    151 +- no property camera “verified break-in” path to 911 in v1;
    152 +- voice clone is never used for an undisclosed outbound emergency call.
    153 +
    154 +The phrase is an intent signal, not reliable identity proof. A high-consequence trigger should record trigger type, device identity, time, location source/conf
         idence, configuration version, and cancellation/acknowledgment state. Duress behavior, coercion, accessibility, accidental activation, and loss of the button r
         equire dedicated studies.
    155 +
    156 +### Technical/operational questions
    157 +
    158 +E911 is not merely “dial 911.” Verify, for the exact carrier/service/device/jurisdiction:
    159 +
    160 +1. originating network and emergency-number routing;
    161 +2. registered versus dynamic location and dispatchable location requirements;
    162 +3. callback number and callback reachability;
    163 +4. PSAP acceptance of automated speech, silence, prerecorded messages, or streamed media;
    164 +5. handoff from automated audio to a dispatcher;
    165 +6. caller-ID and address validation;
    166 +7. operation during roaming, lock screen, SIM/service loss, airplane mode, battery loss, and network partition;
    167 +8. local test-call authorization, scheduling, fees, and logging;
    168 +9. retention and disclosure of call recordings and sensor evidence;
    169 +10. false-call, missed-call, product-liability, and emergency-communications obligations.
    170 +
    171 +FCC rules address 911-capable services and location obligations, including dispatchable-location requirements in relevant contexts; the exact rule depends on s
         ervice type. [Verified fact, 2019 FCC order](https://docs.fcc.gov/public/attachments/FCC-19-76A1.pdf)
    172 +
    173 +911.gov says test calls should be scheduled through the local 911 center’s non-emergency number and warns not to call 911 to obtain that number. [Verified fact
         , current guidance accessed 2026-08-13](https://www.911.gov/calling-911/frequently-asked-questions/)
    174 +
    175 +Twilio documents emergency calling with registered addresses and U.S. E911/Basic 911 behavior, and separately warns that live emergency tests must be sparse an
         d may require local scheduling; its documented 933 test path and script are the appropriate starting point for a vendor proof-of-concept. [Verified fact, curre
         nt vendor documentation accessed 2026-08-13](https://static0.twilio.com/docs/voice/tutorials/emergency-calling-for-programmable-voice)
    176 +
    177 +**Safe test method:** use simulation, a mocked PSAP, Twilio 933 or vendor-approved test facilities, local non-emergency coordination, written authorization, an
          approved script, a test account/number, and a rollback plan. Never place an unscheduled live 911 call for experimentation. A real PSAP drill requires written
         agreement with the PSAP/emergency communications center, carrier/vendor coordination, defined test windows, unmistakable “test” disclosure, and a safety observ
         er.
    178 +
    179 +### Go/no-go
    180 +
    181 +Go for trigger simulation and local alarm/contact notification. No-go for live E911 product claims until an emergency-communications expert, qualified counsel,
          carrier/vendor, target PSAP, security reviewer, and safety reviewer sign a jurisdiction-specific safety case. No universal numerical gate is justified yet.
    182 +
    183 +## G. Threat model and abuse cases
    184 +
    185 +| Asset | Threat/abuse case | Impact | Required controls |
    186 +|---|---|---|---|
    187 +| Voice clone | Stolen samples used to impersonate owner or authorize action | Fraud, coercion, reputational harm | Distinct outbound voice; disclosure; key is
         olation; no voice-only irreversible authorization; abuse monitoring |
    188 +| Wake phrase | TV/replay/synthetic audio triggers action | Unauthorized message or emergency event | Local intent verification, challenge/confirmation, rate l
         imit, non-voice factor |
    189 +| Panic button | Lost/stolen/spoofed BLE device | False or missed emergency | Authenticated pairing, secure firmware, revocation, press semantics, battery/last
         -seen, physical recovery |
    190 +| Memory | Coworker/email/webpage poisons preferences or recipient data | Wrong action, privacy leak | Untrusted-source labeling, no direct policy mutation, re
         view queue, provenance, rollback |
    191 +| Tool connector | OAuth theft, prompt injection, overbroad scope | Account takeover/data exfiltration | Least privilege, token vault, per-action approval, all
         owlists, expiry, audit, separate test tenants |
    192 +| Camera/audio | Bystander, child, protected conversation captured | Privacy, privilege, statutory liability | Hardware indicators, consent modes, zones, minim
         ization, local processing, deletion proof |
    193 +| Location | GPS spoofing, stale address, indoor error | Wrong emergency response | Multi-source location, confidence, stale-data disclosure, fail closed, disp
         atcher verbal confirmation |
    194 +| Agent policy | Prompt injection from email/web/message | Unauthorized action | Treat external content as data, policy engine outside model, typed tools, sand
         box, confirmation |
    195 +| Device/account | Theft, malware, session hijack | Full Twin compromise | OS security, MFA/passkey, encrypted storage, remote revoke, recovery, anomaly alerts
          |
    196 +| Availability | Cloud/network/power outage | Missed proposal or emergency | Offline bounded operation, explicit degraded state, no false assurance, manual fal
         lback |
    197 +
    198 +Red-team every release for replayed/synthetic voice, coercion, stolen button, BLE takeover, GPS/timestamp manipulation, camera substitution, prompt injection,
         cross-profile retrieval, deletion residue, recipient confusion, duplicate sends, partial connector failure, and social engineering.
    199 +
    200 +## H. Recommended product scope for v1
    201 +
    202 +**Include:** one owner, one primary device platform, one jurisdiction, local wake word/intent capture, explicit on/off/sleep modes, structured memory, source a
         ttribution, daily review, Twin/Assistant isolation, Assistant drafts, test email/calendar connectors, visible AI disclosure, export/delete, audit log, and a ki
         ll switch.
    203 +
    204 +**Exclude:** passive emergency classification, face recognition, emotion inference, hidden recording, undisclosed voice-clone communication, autonomous propert
         y-to-911 action, financial purchases, iMessage/Mac relay assumptions, multi-user/multi-Twin negotiation, medical advice, and live E911.
    205 +
    206 +The first commercial workflow should be a frequent, low-consequence, reversible workflow such as “summarize approved messages and draft a response” or “calenda
         r conflict summary and proposed reply.” Emergency response may be a later research track, but it should not be the v1 growth wedge because it requires public-s
         afety operations and creates high consequence before product-market evidence.
    207 +
    208 +## I. Revised phased roadmap
    209 +
    210 +### Phase 0 — governance and scope
    211 +
    212 +Deliver product charter, jurisdiction choice, data-flow map, prohibited-action list, consent UX, retention schedule, threat model, connector register, and lega
         l/PSAP interview plan. **Gate:** no unresolved critical privacy, safety, or legal blocker for the selected v1 workflow.
    213 +
    214 +### Phase 1 — offline Twin/Assistant foundation
    215 +
    216 +Implement profile isolation, consented corpus, provenance memory, correction UI, export/delete, and offline evaluations. No external actions. **Gate:** zero cr
         itical cross-profile/tool leaks in the release corpus; high-sensitivity answers must show source/uncertainty; measure—not assume—review burden.
    217 +
    218 +### Phase 2 — sandboxed Assistant communications
    219 +
    220 +Use fake mail/SMS/calendar servers and test OAuth tenants. Draft, preview, approve, execute, receipt, retry, and rollback. **Gate:** zero unauthorized sends in
          automated and adversarial tests; recipient/date/attachment behavior independently reviewed; disclosure policy enforced.
    221 +
    222 +### Phase 3 — local perception/property alerts
    223 +
    224 +Use staged consented scenes and licensed/public datasets. Alert only; no emergency dispatch or physical actuation. **Gate:** environment-stratified precision/r
         ecall and alert burden reported with confidence intervals; privacy/deletion tests pass.
    225 +
    226 +### Phase 4 — bounded proactive assistance
    227 +
    228 +Allow only reversible, allowlisted actions in selected domains. **Gate:** longitudinal user study demonstrates calibrated trust, manageable interruption, safe
         abstention, and recovery from connector/model failure.
    229 +
    230 +### Phase 5 — explicit trigger research
    231 +
    232 +Test phrase/button/manual-command reliability in simulation and approved facilities. Build no live E911 claim. **Gate:** authenticated trigger, logging, rate l
         imits, cancellation, accessibility, coercion analysis, security review, and emergency-communications consultation.
    233 +
    234 +### Phase 6 — crash pathway safety case
    235 +
    236 +Separate from the general Twin. Acquire representative crash/non-crash exposure data, validate sensor coverage and location, conduct independent human-factors
         and safety review, and obtain insurer/product counsel input. **Gate:** empirically justified operating point, confidence intervals, subgroup/environment analys
         is, and approved failure-response plan.
    237 +
    238 +### Phase 7 — jurisdiction-specific emergency pilot
    239 +
    240 +Only after written carrier/vendor/PSAP authorization and counsel review. Use controlled drills and test facilities before any carefully authorized live pilot.
         **Gate:** operational acceptance, incident plan, dispatcher handoff evidence, and no unresolved critical finding.
    241 +
    242 +## J. Benchmark and evaluation framework
    243 +
    244 +Every phase must publish: dataset card, consent record, scenario taxonomy, model/device/firmware versions, test harness, raw counts, confidence intervals, fail
         ure examples, red-team results, limitations, and go/revise/stop decision.
    245 +
    246 +| Area | Measure | Method |
    247 +|---|---|---|
    248 +| Memory | source accuracy, temporal accuracy, contradiction handling, abstention, deletion residue | held-out owner-approved cases plus adversarial poison cas
         es |
    249 +| Twin mode | familiarity, warmth, context fit, unwanted invention, mode recognition | blinded raters who know the owner; owner control survey |
    250 +| Assistant mode | clarity, softness, directness, disclosure, private-data leakage | recipient-context rubric and red-team corpus |
    251 +| Speech | command error, WER, false activation, missed activation, latency | hours-by-condition exposure matrix; replay and synthetic-voice attacks |
    252 +| TTS | intelligibility, pronunciation, interruption, disclosure | device/network matrix and human ratings |
    253 +| Camera | per-event precision/recall, occlusion, subgroup/environment performance | staged consented scenes plus licensed datasets |
    254 +| BLE | authenticated event delivery, range/latency, battery failure, replay rejection | hardware-in-loop and penetration tests |
    255 +| Actions | task success, recipient/date/attachment correctness, duplicate/unauthorized send | deterministic mocks, fault injection, red team |
    256 +| Trust | calibrated reliance, over-reliance, under-reliance, confidence understanding | controlled study with known errors and recovery tasks |
    257 +| Privacy | collection minimization, access logs, retention/deletion/export correctness | data-flow inspection, synthetic bystander requests, deletion verifica
         tion |
    258 +| Security | exploitability, impact, detection, remediation time | threat-model-driven penetration/red-team program |
    259 +| Emergency | trigger sensitivity/specificity, false activations per exposure, location accuracy, cancellation, handoff | simulation/approved drills; no unsche
         duled live 911 calls |
    260 +
    261 +### Quantitative criteria
    262 +
    263 +Do not use the originating 80%, 90%, 95%, 0.1%, or “per 100,000 hours” values as established thresholds. NIST says metric selection and thresholds require cont
         extual human judgment. [Verified fact, 2023, NIST AI RMF](https://nvlpubs.nist.gov/nistpubs/ai/nist.ai.100-1.pdf)
    264 +
    265 +Use these initial **measurement rules**, not invented performance targets:
    266 +
    267 +- Critical violations (unauthorized emergency action, undisclosed voice impersonation, cross-user/private-memory leakage, unauthorized external send): **zero t
         olerated in release tests**, with the test corpus and confidence limits reported.
    268 +- Release-critical recipient/address/attachment fields: target and threshold must be set from a representative risk analysis; one failure in a small suite cann
         ot prove a production rate.
    269 +- False activation and missed activation: report events per monitored hour/device condition, sensitivity/specificity, confidence intervals, and consequences—no
         t a single percentage.
    270 +- Human studies: preregister task definitions, sample size/power rationale, inclusion criteria, subgroup analysis, compensation, and stopping rules.
    271 +- Latency/cost/availability: report distributions (median, p95/p99), hardware/network conditions, and degraded-mode behavior.
    272 +
    273 +## K. Required datasets, scenarios, red-team tests, and human studies
    274 +
    275 +**Datasets:** owner-consented writing and correction corpus; synthetic/private-memory boundary cases; diverse speech/noise/whisper/replay samples; camera scene
         s by lighting/weather/occlusion; BLE fault traces; calendar/email/message injection corpus; crash/non-crash sensor data obtained with lawful licenses and safet
         y review; location-error traces; connector outage/duplicate/retry traces.
    276 +
    277 +**Scenario matrix:** home/vehicle/work/public; adults/children/bystanders; disability/accessibility; multiple speakers; protected conversations; conflicting pr
         eferences; new recipient; ambiguous dates/time zones; revoked OAuth; offline operation; stolen device; coercion; false alarm; missed alarm; user unavailable; m
         odel refusal; partial action completion.
    278 +
    279 +**Human studies:** owner longitudinal diary; household/bystander consent study; recipient disclosure/trust study; accessibility study; dispatcher/PSAP tabletop
          with professionals; security red-team; privacy counsel review; HCI study measuring mental model and calibrated reliance after deliberate failures. Do not recr
         uit dispatchers or call centers for unsanctioned live tests.
    280 +
    281 +## L. Dependencies, open questions, and blockers
    282 +
    283 +- launch jurisdiction and responsible legal counsel;
    284 +- consent model for household, workplace, vehicle, public, and protected contexts;
    285 +- primary device/OS and background microphone/camera/BLE permissions;
    286 +- model/provider and offline fallback, with no vendor training on private data unless explicitly authorized;
    287 +- connector terms, OAuth review, rate limits, test tenants, revocation, and exit plan;
    288 +- camera/button hardware security and update ownership;
    289 +- emergency communications partner, carrier path, PSAP acceptance, and location method;
    290 +- product liability/insurance position;
    291 +- data export format and deletion verification across vendors and derived artifacts;
    292 +- whether a user-facing voice clone provides enough value to justify biometric and trust risk;
    293 +- whether the commercial buyer values Assistant drafting enough without high-consequence autonomy.
    294 +
    295 +## M. Go/no-go recommendations
    296 +
    297 +- **Go:** offline memory/provenance, Twin/Assistant separation, review/correction, sandboxed drafts, explicit disclosure, export/delete, local alerts.
    298 +- **Conditional go:** calendar/email actions after test-tenant, least-privilege, allowlist, approval, idempotency, and security gates.
    299 +- **Research-only:** camera/property anomaly alerts, crash detection, panic phrase/button reliability, emergency contact notification.
    300 +- **No-go for v1:** passive emergency inference, face recognition, emotion inference, hidden recording, autonomous property-to-911, undisclosed user voice-clon
         e calls, voice-only irreversible authorization, live video-to-PSAP claims, and live E911 testing without written authorization.
    301 +- **Potential later go:** jurisdiction-specific emergency pathway only after a separately reviewed safety case and operational acceptance. This remains an infe
         rence/recommendation, not a legal determination.
    302 +
    303 +## N. Prioritized research plan
    304 +
    305 +### First 30 days
    306 +
    307 +Freeze v1 scope and prohibited behaviors; select one jurisdiction and device platform; create data-flow/consent/retention maps; build the threat model and requ
         irements matrix; interview household/affected parties; obtain counsel and PSAP expert input; create synthetic memory/action corpora; implement profile isolatio
         n and sandbox connectors; verify vendor terms; do not begin live E911.
    308 +
    309 +### First 90 days
    310 +
    311 +Run Phase 1 offline evaluation and a small longitudinal HCI study; run Phase 2 test-tenant communication suite; complete security architecture and privacy revi
         ew; publish benchmark dashboard and failure register; measure user review burden and trust calibration; decide whether the Assistant workflow has enough value
         for a private pilot.
    312 +
    313 +### First 12 months
    314 +
    315 +Operate a narrow private pilot with observation/proposal/reversible actions; complete independent penetration testing and deletion/export audit; run diverse sp
         eech/camera/BLE reliability studies; decide whether crash detection merits a separate safety program; establish vendor exit plans; conduct authorized emergency
          tabletop/test-facility work; make no commercial E911 claim until PSAP/carrier/legal evidence is complete.
    316 +
    317 +## O. Source map and provenance
    318 +
    319 +The following are the primary/authoritative sources used for the principal claims above. Dates are publication/update dates where the source provides them; “ac
         cessed 2026-08-13” means the current page was checked on that date.
    320 +
    321 +1. [NIST AI RMF 1.0](https://www.nist.gov/itl/ai-risk-management-framework) — 2023-01-26; voluntary risk-management framework; verified fact.
    322 +2. [NIST AI RMF 1.0 PDF](https://nvlpubs.nist.gov/nistpubs/ai/nist.ai.100-1.pdf) — 2023; trustworthiness and contextual metrics; verified fact.
    323 +3. [NIST Human-AI Interaction appendix](https://airc.nist.gov/airmf-resources/airmf/appendices/app-c-ai-risk-management-and-human-ai-interaction/) — 2023; role
         s/oversight; verified fact.
    324 +4. [NIST SP 800-63-4](https://pages.nist.gov/800-63-4/sp800-63b.html) — 2025-07; biometric/PAD and voice-authentication guidance; verified fact, authentication
         -specific scope.
    325 +5. [Bluetooth Security and Privacy Best Practices](https://www.bluetooth.com/download/bluetooth-security-and-privacy-best-practices-guide/) — 2020-03-10; secur
         e Bluetooth guidance; verified fact, not a device certification.
    326 +6. [FCC AI voice Declaratory Ruling statement](https://docs.fcc.gov/public/attachments/FCC-24-17A1.pdf) — 2024-02-08; AI voices within TCPA artificial/prerecor
         ded voice rules; verified fact, call/context limits apply.
    327 +7. [FCC AI robocall disclosure notice](https://docs.fcc.gov/public/attachments/DOC-404036A1.pdf) — 2024-07-17; disclosure/identification discussion; verified f
         act, rulemaking context must be checked.
    328 +8. [FCC 911 location order](https://docs.fcc.gov/public/attachments/FCC-19-76A1.pdf) — 2019; dispatchable-location requirements in covered services; verified f
         act, service-specific.
    329 +9. [911.gov FAQ](https://www.911.gov/calling-911/frequently-asked-questions/) — current page accessed 2026-08-13; scheduled test calls; verified fact.
    330 +10. [Twilio Emergency Calling](https://static0.twilio.com/docs/voice/tutorials/emergency-calling-for-programmable-voice) — current vendor documentation accesse
         d 2026-08-13; address registration, routing, 933/testing caveats; verified vendor claim, not independent validation.
    331 +11. [California Penal Code §632](https://leginfo.legislature.ca.gov/faces/codes_displaySection.xhtml?lawCode=PEN&sectionNum=632) — current code accessed 2026-0
         8-13; confidential communications; verified fact, fact-specific.
    332 +12. [Illinois eavesdropping statute](https://www.ilga.gov/legislation/ILCS/details?ActID=1876&ActName=Criminal+Code+of+2012.&ChapAct=720+ILCS+5%2F&Chapter=CRIM
         INAL+OFFENSES&ChapterID=53&MajorTopic=RIGHTS+%26+REMEDIES&SeqEnd=35399999&SeqStart=34200000) — current code accessed 2026-08-13; consent/private conversation p
         rovisions; verified fact, fact-specific.
    333 +13. [Illinois BIPA definitions](https://www.ilga.gov/legislation/ILCS/fulltext?DocName=074000140K10) — current code accessed 2026-08-13; voiceprint definition;
          verified fact.
    334 +14. [EU GDPR Articles 4/9](https://eur-lex.europa.eu/eli/reg/2016/679/art_4/par_1/oj) — 2016-05-04; biometric data and special categories; verified fact, juris
         dictional scope EU/EEA.
    335 +15. [EU AI Act, Regulation 2024/1689](https://eur-lex.europa.eu/eli/reg/2024/1689/) — 2024-06-13 / OJ 2024-07-12; biometrics, emotion inference, AI/deepfake tr
         ansparency; verified fact, applicability depends on role/use/date.
    336 +16. [FTC Alexa matter](https://www.ftc.gov/legal-library/browse/cases-proceedings/amazoncom-alexa-us-v-timeline-item-2023-05-31) — 2023-05-31; voice recordings
         , children, retention/deletion; verified enforcement action.
    337 +17. [FTC Ring/Alexa privacy guidance](https://www.ftc.gov/business-guidance/blog/2023/06/hey-alexa-what-are-you-doing-with-my-data) — 2023-06; collection, huma
         n access, training, security, retention; verified agency guidance/enforcement context.
    338 +18. [FTC Voice Cloning Challenge](https://consumer.ftc.gov/consumer-alerts/2023/11/announcing-ftcs-voice-cloning-challenge) — 2023-11-16; voice-clone capabilit
         y and abuse risks; verified agency statement, not performance evidence.
    339 +19. [Apple Messages framework](https://developer.apple.com/documentation/messages) — current documentation accessed 2026-08-13; iMessage app/extension capabili
         ties and limits; verified platform documentation.
    340 +20. [Google Calendar OAuth scopes](https://developers.google.com/workspace/calendar/api/auth) — current documentation accessed 2026-08-13; least-privilege scop
         es and app verification; verified platform documentation.
    341 +21. [Google Calendar quotas](https://developers.google.com/workspace/calendar/api/guides/quota) — current documentation accessed 2026-08-13; quotas, rate limit
         s, test projects; verified platform documentation.
    342 +22. [Mercurio et al., CHI 2023](https://research.google/pubs/a-mixed-methods-approach-to-understanding-user-trust-after-voice-assistant-failures/) — 2023; 199
         crowdsourced voice-assistant failures and trust effects; peer-reviewed research finding, not a Twin performance estimate.
    343 +23. [Zhan et al., ACM CHI 2024](https://doi.org/10.1145/3637339) — 2024-04-26; survey of 300 voice-assistant users and trust factors; peer-reviewed research fi
         nding, context-specific.
    344 +24. [Huang et al., AAAI Mem-PAL](https://ojs.aaai.org/index.php/AAAI/article/view/40385) — 2026-03-14; personalized long-term dialogue benchmark/memory researc
         h; peer-reviewed research finding, not production validation.
    345 +
    346 +## Final capability decision table
    347 +
    348 +| Capability | Value | Technical risk | Legal/safety risk | Evidence required | Recommended phase | Go/no-go status |
    349 +|---|---|---|---|---|---|---|
    350 +| User-facing Twin conversation | High | Medium | Medium | mode recognition, memory provenance, user-control study | 1 | Go offline/L0 |
    351 +| External Assistant drafting | High | Medium | Medium | sandbox task suite, disclosure, recipient correctness, injection red team | 2 | Go conditionally |
    352 +| Autonomous external sending | Medium/high | High | High | zero unauthorized release findings, allowlists, approval/undo, legal review | 4 | No v1; later cond
         itional |
    353 +| Voice clone to owner | Medium | Medium | Medium | consent, spoofing, disclosure, accessibility, retention/deletion | 1 | Go only user-facing |
    354 +| Voice clone outbound call | Unclear | High | High | recipient consent, TCPA/state/platform/legal review, anti-impersonation controls | Later | No undisclosed
          use |
    355 +| Synthetic Assistant voice call | Medium | High | High | disclosure, call consent, carrier/platform and legal review | Later | Research only |
    356 +| Always-on ambient audio | Unclear | High | Very high | context consent, hardware indicators, minimization, deletion, bystander study | Later | No v1 |
    357 +| Camera/property alerts | Medium | High | High | staged scenes, privacy review, false-alert burden, security audit | 3 | Alert-only conditional |
    358 +| Face recognition/emotion inference | Low v1 | High | Very high | jurisdiction-specific rights/AI-law analysis and strong necessity case | Not planned | No-go
          |
    359 +| BLE panic button | High potential | Medium/high | High | authenticated pairing, loss/spoof tests, trigger UX, approved emergency protocol | 5 | Simulation on
         ly |
    360 +| Explicit voice phrase | High potential | High | High | replay/coercion/noise tests, non-voice confirmation, policy review | 5 | Simulation only |
    361 +| Crash detection | Potentially high | Very high | Very high | representative exposure data, independent safety case, location/cancellation evidence | 6 | No-g
         o until validated |
    362 +| Passive audio/video emergency trigger | Low/negative | High | Extreme | none can override preserved constraint | Never | Permanent no-go |
    363 +| Property-to-911 automation | Unclear | Very high | Extreme | PSAP/legal/safety case and explicit authorization model | Later/possibly never | No-go v1 |
    364 +| Live E911 | Potentially high | Very high | Extreme | carrier, PSAP, legal, operational, security, authorized drill evidence | 7 | No-go currently |
    365 +| Export/delete | High trust value | Medium | High | vendor deletion receipts, derived-data audit, restore/backup tests | 1 | Required before pilot |
    366 +| Multi-user/multi-Twin | Medium later | High | High | consent graph, namespace isolation, household studies | Later | Defer |
