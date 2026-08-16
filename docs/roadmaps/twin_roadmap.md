# Project Twin: V1 Development Roadmap

Based on the evidence-grounded feasibility and safety research, this roadmap structures the development of Twin into a coherent plan for a **local-first, single-user assistant** with strict safety boundaries.

---

## Phase 1: Architecture & Design

### 1.1 The Dual-Profile System
- **Twin Mode:** Warm, personalized, and familiar (Owner-facing only).
- **Assistant Mode:** Clearly identifiable as AI, softer, direct, and professional (External-facing).
- **Boundary Design:** Ensure zero leakage of private memory or voice identity into external actions.

### 1.2 The 7-Plane Architecture Specification
- **Sensor Plane:** Define local wake-word/intent capture, hardware adapters, and ephemeral buffers.
- **Evidence Plane:** Design immutable event provenance, consent states, source confidence, and retention deadlines.
- **Memory Plane:** Architect working, episodic, and semantic records.
- **Profile Plane:** Isolate Twin and Assistant namespaces, prompts, and retrieval filters.
- **Policy Plane:** Define capability, consent, and approval restrictions.
- **Action Plane:** Design idempotent connectors (draft-first workflows, allowlists, previews).
- **Evaluation Plane:** Setup versioned test cases and release gates.

### 1.3 Safety & Legal Baseline
- **Exclude from V1:** Passive audio/video emergency inference, undisclosed voice-cloning calls, and live E911 deployment.
- **Include in V1:** Explicit hardware/software triggers and a daily review/correction loop for the user.

---

## Phase 2: Core Build & Implementation

### 2.1 Foundational Infrastructure
- Set up local-first processing (LLM, TTS, STT) prioritizing privacy and data ownership.
- Implement the **Policy Machine**: `input -> consent filter -> provenance -> bounded interpretation -> memory proposal -> review -> draft -> approval -> execution`.

### 2.2 Memory & Evidence Engines
- Build structured preference records with source attribution and confidence scoring.
- Implement the Daily Review UI/UX: Allowing the user to confirm, correct, or delete proposed memories to prevent poisoned inferences.

### 2.3 Sensor Integration
- Integrate explicit intent triggers (e.g., Bluetooth button, specific wake-word) over passive continuous listening.
- Implement secure Bluetooth pairing, encrypted transport, and physical-loss revocation.

### 2.4 Action & Connector Layer
- Develop draft-first communication workflows for Email/Calendar/Messages using test accounts.
- Implement dry-run, timeout, and rollback mechanisms for all external actions.

---

## Phase 3: Testing & Evaluation

### 3.1 Component Testing
- **Speech Recognition:** Test command error rates by noise, distance, accent, and network loss. Measure wake-word false activations against hours of monitored audio.
- **Text-to-Speech (TTS):** Test intelligibility, interruption handling, and explicit AI disclosure for external communications.
- **Memory Integrity:** Verify that contradictions remain visible for user review rather than being silently averaged out by the LLM.

### 3.2 Security & Adversarial Testing
- **Voice Authentication:** Test against replay, synthesis, coercion, and shared speakers. Ensure voice is *not* the sole gate for irreversible actions.
- **Boundary Testing:** Red-team the separation between Twin and Assistant modes.

### 3.3 Graceful Degradation & HCI
- Test system behavior during degraded network conditions and power failures.
- Evaluate the HCI of the Daily Review mechanism—measure user fatigue and correction accuracy.
