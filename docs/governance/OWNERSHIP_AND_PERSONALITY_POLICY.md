# Project Twin: Personality Data, Voice Cloning, and IP Ownership Policy

**Document Version:** 1.0.0  
**Effective Date:** 2026-08-16  
**Status:** Approved & Formally Recorded

---

## 1. Absolute User Ownership Contract

The user retains 100% intellectual property, biometric rights, and digital personality ownership over all data created, ingested, or derived by Project Twin.

### 1.1 In-Scope Artifacts
- **Raw Audio & Video Captures**: Any speech samples, acoustic fingerprints, or room telemetry.
- **Biometric Voiceprints & Synthesizers**: Personal voice cloning models, phonetic pitch maps, and acoustic adapters.
- **Memory Graphs & Vector Embeddings**: In-memory BM25 indexes, semantic vectors, and topic association maps.
- **Derived Personality Profiles**: System prompts, behavioral preferences, conversational tone tunings, and correction histories.

---

## 2. Model Training & Provider Retention Prohibitions

1. **Zero Third-Party Training**:
   - No data processed by Twin may be used by any foundation model provider for pre-training, fine-tuning, RLHF, or evaluation without separate, explicit, signed legal authorization.
2. **Local Model Fine-Tuning**:
   - If the user chooses to fine-tune a local model (e.g., LoRA adapter on local Ollama/Llama.cpp), weights and adapter checkpoints remain strictly on local storage under the same encryption controls as `SQLiteMemoryStore`.
3. **Revocation of Provider Route**:
   - If a cloud provider alters its terms of service or privacy posture, the user can instantly toggle `cloud_routing_enabled = False`, immediately locking all inference to local providers.

---

## 3. Voice Cloning Legal & Ethics Framework

| Voice Clone Application | Authorization Level | Mandatory Technical Controls | Legal & Disclosure Requirements |
|---|---|---|---|
| **Local Companion Voice (Twin Mode)** | Consented by owner | Synthesizer runs on local hardware (`LocalTTS` / `PiperTTS`). | Restricted to local private speakers; zero outbound broadcast. |
| **Outbound Draft Voice (Assistant Mode)** | **STRICTLY SYNTHETIC AI VOICE** | Distinct synthetic voice timbre; user clone prohibited. | Outbound audio must contain automated AI watermark and disclosure preamble. |
| **User Voice Message Draft** | Explicit per-message interactive approval | User voice clone permitted only if explicitly checked by user. | Recipient must be provided with visible and audible AI generation metadata. |
| **Undisclosed Voice Cloning** | **PERMANENTLY PROHIBITED** | Denied at policy engine level (`PROHIBITED_ACTIONS`). | Prohibited under FTC impersonation rules and California biometric privacy standards. |
