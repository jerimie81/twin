# Project Twin: Privacy-First Personal AI Control Plane

[![Test Suite](https://img.shields.io/badge/pytest-99%20passed-brightgreen.svg)](tests/)
[![Architecture](https://img.shields.io/badge/architecture-local--first-blue.svg)](docs/roadmaps/)
[![License](https://img.shields.io/badge/license-CC--BY--4.0--Research-orange.svg)](docs/research/)
[![Python](https://img.shields.io/badge/python-3.11%20%7C%203.12%20%7C%203.13-blue.svg)](pyproject.toml)

**Project Twin** is an offline-first, provider-neutral personal AI assistant and control plane built around strict privacy isolation, deterministic policy gates, and human-in-the-loop approvals.

Twin implements a **dual-profile architecture**:
1. **Twin Mode (Owner-Facing)**: Warm, personalized companion operating strictly within local private memory.
2. **Assistant Mode (External-Facing)**: Professional, concise, softer-tone entity with mandatory AI disclosure banners and strict draft-preview-approve lifecycle controls.

---

## Key Architectural Principles

- **Local-First Control Plane**: Identity, memories, approvals, and audit logs remain strictly on local disk with SQLite Write-Ahead Logging (WAL) and SHA-256 hash chaining.
- **Provider Neutrality**: Swappable inference engine (`MockProvider`, `LocalProvider` for Ollama/Llama.cpp, or policy-controlled cloud adapters) without vendor lock-in.
- **Zero Deletion Residue**: Memory tombstoning backed by SQLite database VACUUM scrubbing to prevent residual artifact retention.
- **Draft-First External Actions**: Irreversible external communications (email, calendar, messages) require explicit user preview and human authorization.
- **Bounded Proactive Assistance**: Multi-step action engine with confidence-calibrated abstention, clarification loops, and full step undo.
- **Strict Emergency Boundary**: Permanent prohibitions against autonomous 911/PSAP dialing, physical locking/unlocking, or ambient diagnostic claims. All emergency pilot workflows operate strictly within certified simulated drill test environments.

---

## System Architecture

```mermaid
flowchart TD
    User([User / Owner]) <-->|Local CLI / TUI| ControlPlane[Local Control Plane]
    
    subgraph ControlPlane[Local Control Plane]
        Router[Data Classification & Routing Policy]
        Policy[Policy Engine & Prohibitions]
        Memory[Durable SQLite Memory Store & BM25 Index]
        Audit[Append-Only Hash-Chained Audit Log]
    end

    Router -->|Local / Redacted| Provider[Inference Provider Interface]
    Provider --> Mock[Mock Provider]
    Provider --> Local[Local Ollama / Llama.cpp]
    Provider -.->|Explicit Policy Only| Cloud[Policy-Gated Cloud Model]

    ControlPlane -->|Draft -> Preview -> Approve| Drafting[Assistant Drafting Engine]
    Drafting --> Connectors[Sandboxed Connectors: Email / Calendar / Message]

    ControlPlane --> Proactive[Bounded Proactive Engine & Multi-Step Undo]
    ControlPlane --> Sensors[Perception: WakeWord, BLE Button, Anomaly Detector]
    ControlPlane --> Safety[Crash Classifier & Simulated Drill Pilot Compliance]
```

---

## Implemented Modules & Roadmaps

| Phase | Module / Package | Description | Test Status |
|---|---|---|---|
| **Phase 1** | `twin.config`, `twin.profiles`, `twin.routing`, `twin.memory`, `twin.audit`, `twin.policy`, `twin.review` | Local control plane, data classification, hash-chained audit, daily review. | **Passed** |
| **Phase 2** | `twin.connectors`, `twin.drafting`, `twin.drafting.resolution` | Sandboxed fake email/calendar/message connectors, draft lifecycle, injection defense. | **Passed** |
| **Phase 3** | `twin.perception` (STT, TTS, WakeWord, BLE, Anomaly, Retention) | Local acoustic anomaly detection, anti-replay BLE button, hardware mute invariants. | **Passed** |
| **Phase 3A**| `twin.appliance` (Roles, Routine, Accessibility) | Multi-role RBAC, routine deviation baseline tracker, multimodal accessible feedback. | **Passed** |
| **Phase 4** | `twin.proactive` (Engine, Types, Metrics) | Bounded multi-step proactive workflows, ambiguity clarification, cohort metrics, undo. | **Passed** |
| **Phase 5** | `twin.triggers` (Engine, Types) | Explicit user-triggered countdowns, synthetic audio & TV anti-spoofing rejection. | **Passed** |
| **Phase 6** | `twin.safety.crash_safety` | Telemetry classifier (phone drops vs crash pulses) & multi-stakeholder signoff gates. | **Passed** |
| **Phase 7** | `twin.safety.pilot_compliance` | Certified test facility drill validator & simulated dispatcher handoff contracts. | **Passed** |
| **Storage** | `twin.storage` (`SQLiteMemoryStore`, `SQLiteAuditLog`, `SnapshotManager`) | SQLite WAL persistence, zero-residue scrubbing, PBKDF2/AES-GCM encrypted snapshot portability. | **Passed** |
| **Search**  | `twin.memory.vector_index` (`LocalMemoryIndex`) | In-memory BM25 ranked search over memory records with zero cloud exposure. | **Passed** |
| **Fuzzing** | `twin.evaluation.adversarial_fuzzer`, `twin.evaluation.perturbation` | Automated red-team injection fuzzer (`ASR=0.0`) & Gaussian noise telemetry perturbation. | **Passed** |

---

## Installation & Setup

### Requirements
- Python 3.11+
- SQLite 3.35+

### Installation
```bash
git clone https://github.com/jerimie81/twin.git
cd twin

# Create virtual environment
python3 -m venv .venv
source .venv/bin/activate

# Install package and test dependencies
pip install -e .
```

---

## Running the Test Suite

Project Twin features 99 unit, integration, and security tests:

```bash
# Run full test suite
pytest -v

# Run with coverage report
pytest --cov=twin tests/
```

---

## CLI Usage Guide

Project Twin provides a unified CLI:

```bash
# Check system status, operating mode, provider, and active profile
python -m twin.cli.main status

# Run Daily Review of proposed memories
python -m twin.cli.main review --action list
python -m twin.cli.main review --action export

# Generate response with configured provider and profile disclosure
python -m twin.cli.main generate "What is on the schedule today?" --profile assistant

# Inspect sandboxed connector registry
python -m twin.cli.main connectors --action status

# Review drafting queue
python -m twin.cli.main draft list

# Check proactive assistance status or trigger action rollback
python -m twin.cli.main proactive --action status
python -m twin.cli.main proactive --action undo --task-id task-123

# Validate safety drill execution against compliance gates
python -m twin.cli.main safety --drill-facility "Certified Range Alpha"
```

---

## Security & Privacy Invariants

1. **Zero Undisclosed Impersonation**: Outbound Assistant drafts require visible AI disclosure banners by default.
2. **Strict Profile Isolation**: Twin private memories are isolated from the Assistant retrieval scope unless explicitly approved.
3. **Data Routing Boundary**: `local_only` data is blocked from external networks; `redactable` data is stripped of PII prior to permitted transmission.
4. **Tamper-Evident Auditability**: Every state change produces an immutable audit record chained via SHA-256 hashes.
5. **No Autonomous Dispatch**: Passive audio or property signals cannot autonomously dispatch emergency services.

---

## Repository Structure

```
.
├── src/
│   └── twin/
│       ├── appliance/      # Phase 3A: Assisted-living RBAC, routine baselines, accessibility
│       ├── audit/          # Cryptographic append-only audit log
│       ├── cli/            # Unified CLI commands
│       ├── config/         # Pydantic settings & offline defaults
│       ├── connectors/     # Sandboxed email/calendar/message connectors
│       ├── drafting/       # Human-in-the-loop drafting engine & resolution
│       ├── evaluation/     # Adversarial red-teaming & telemetry perturbation harnesses
│       ├── indicators/     # System status badges & disclosure banners
│       ├── memory/         # MemoryRecord lifecycle & BM25 local index
│       ├── perception/     # STT/TTS adapters, wake-word, BLE button, anomaly detection
│       ├── policy/         # Hard prohibitions & human-approval policy rules
│       ├── proactive/      # Bounded multi-step assistance & undo
│       ├── profiles/       # Twin vs Assistant isolation profiles
│       ├── providers/      # Provider interface (Mock, Local Ollama, Cloud, Hybrid)
│       ├── review/         # Daily memory review session manager
│       ├── routing/        # Data classification & provider routing evaluator
│       ├── safety/         # Crash safety case & emergency pilot drill compliance
│       ├── storage/        # SQLite WAL memory & audit stores, encrypted portability
│       └── triggers/       # Explicit trigger engine & anti-spoofing rejection
├── tests/                  # 99 comprehensive pytest verification tests
├── docs/                   # Roadmaps, research feasibility reports, and design specs
├── PROJECT_PROGRESS.md     # Multi-phase engineering tracker & evidence ledger
└── pyproject.toml          # Project configuration & dependencies
```

---

## License

This project is licensed under the [CC-BY-4.0-Research](docs/research/) license for research and educational purposes.
