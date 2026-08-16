# Project Twin: Sensitive-Space Ingestion Rules & Privacy Indicators

**Document Version:** 1.0.0  
**Effective Date:** 2026-08-16  
**Status:** Approved & Formally Recorded

---

## 1. Sensitive-Space Geofencing & Exclusion Policy

To respect reasonable expectations of privacy in domestic and personal environments, Project Twin implements spatial and temporal capture blacklists.

### 1.1 Category Exclusions
- **Bedrooms & Sleeping Quarters**: Ambient microphones transition automatically to `SLEEP` during scheduled sleep windows unless an explicit physical override is active.
- **Bathrooms & Personal Hygiene Areas**: **PERMANENT ZERO-CAPTURE ZONE**. Hardware sensors prohibited from placement in or ingestion from personal hygiene spaces.
- **Medical Consultations / Therapy Sessions**: User can issue a single voice command `"Twin, private mode"` or toggle the CLI to engage `POLICY_LOCKDOWN`, dropping all audio streams immediately.
- **Legal / Financial Consultations**: Prohibited from automatic memory extraction. STT stream is unpersisted and volatile.

---

## 2. Multi-Modal Privacy Indicators

In accordance with California privacy statutes and international privacy standards, the system must never ingest audio, video, or property signals without active, visible, and unambiguous indicators.

| Ingestion Mode | Hardware Physical Indicator | Software Indicator (CLI / TUI) | Acoustic Indicator | Non-Bypassable Invariant |
|---|---|---|---|---|
| **Active Listening (Wake Word Triggered)** | Solid Blue/Green Front LED (min 150 mcd luminosity). | `[LISTENING...]` top banner in terminal / dashboard. | Ascending chime (440Hz -> 880Hz). | LED is hard-wired in series with microphone bias circuitry on hardware boards. |
| **Hardware Muted** | Solid Red LED (hard-wired to switch power rail). | `[MUTED: HARDWARE SWITCH ENGAGED]` red badge. | Mechanical switch audible click down. | Driver-level interrupt drops all audio ADC buffers immediately. |
| **Sleep Mode** | Pulsing Amber LED (1s period). | `MODE: SLEEP (SENSORS DISARMED)`. | Descending chime (440Hz -> 220Hz). | Background audio worker threads are halted. |
| **Active Camera Sensing (Staged Research)** | Flashing White Camera Strobe. | `[VISION: ACTIVE RESEARCH BENCH]`. | Periodic 10-second subtle audio pulse. | Camera shutter closes mechanically when idle. |

---

## 3. Non-Capture Verification Tests

Automated regression test suites continuously verify the following invariants:
1. `test_wakeword_hardware_mute_invariant` in [`tests/test_wakeword_and_mute.py`](file:///home/redrum/.gemini/projects/twin/tests/test_wakeword_and_mute.py#L22): Audio streams submitted during `MUTED_HARDWARE` fail closed with `is_muted=True` and zero transcription.
2. `test_wakeword_sleep_and_off_modes_prohibit_capture` in [`tests/test_wakeword_and_mute.py`](file:///home/redrum/.gemini/projects/twin/tests/test_wakeword_and_mute.py#L35): Submitting wake word during `SLEEP` or `OFF` operating modes returns `None` and triggers zero downstream processing.
