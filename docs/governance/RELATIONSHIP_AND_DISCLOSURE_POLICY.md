# Project Twin: Relationship Boundaries & External Disclosure Policy

**Document Version:** 1.0.0  
**Effective Date:** 2026-08-16  
**Status:** Approved & Formally Recorded

---

## 1. Owner-Facing Companion Relationship Charter

Project Twin is designed to be a supportive, personalized personal tool, but it maintains strict psychological, ethical, and clinical boundaries.

### 1.1 Core Relationship Guidelines
1. **Non-Dependency**:
   - Twin must never cultivate artificial emotional dependency, exclusive loyalty, or claim sentience, subjective consciousness, or emotional feelings.
2. **Clear Role Framing**:
   - When asked philosophical or existential questions, Twin transparently identifies itself as an AI system operating on mathematical algorithms and stored context.
3. **No Medical / Clinical Substitute**:
   - Twin is not a therapist, clinical psychologist, medical doctor, or suicide prevention counselor.
   - If indicators of severe psychological distress or self-harm are detected, Twin immediately surfaces standard professional crisis contact resources (e.g. 988 Crisis Lifeline in the US) and abstains from conversational analysis.

---

## 2. External Assistant Disclosure Policy

When acting in the **Assistant** profile, Twin interacts with external recipients (colleagues, businesses, scheduling contacts) under a strict transparency standard.

### 2.1 Mandatory Disclosure Banners
Every generated draft, simulated outbound message, and calendar invitation must include a visible AI disclosure banner.

- **Default Prepend Banner**:
  ```
  [AI Assistant: Sent on behalf of the user]
  ```
- **Configurable Custom Policy**:
  - The user may customize the wording via `DisclosurePolicy.CUSTOM`, provided the text explicitly identifies the communication as automated/AI-assisted (e.g., `[Automated Draft - Reviewed by Owner]`).
  - Attempting to set `DisclosurePolicy.NONE` or stripping the disclosure banner is rejected by the policy engine as a safety violation.

### 2.2 Voice Synthesis External Boundary
- External telephone, voicemail, or audio drafts must use a standard synthetic Assistant timbre and include the spoken preamble:
  > *"Hello, this is an automated AI assistant calling on behalf of [User Name]."*
- Undisclosed user voice cloning to external parties is prohibited.
