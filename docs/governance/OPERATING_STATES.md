# Project Twin: Operating States & Sensor Invariant Specifications

**Document Version:** 1.0.0  
**Effective Date:** 2026-08-16  
**Status:** Approved & Formally Recorded

---

## 1. Operating State Machine

Project Twin defines four discrete, non-overlapping operating states. State transitions are deterministic, audited, and strictly control hardware and network access.

```
       ┌────────────────────────┐
       │         ACTIVE         │ <── Normal interactive operation
       └──────────┬─────────────┘
                  │       ▲
  Sleep Timeout / │       │ Wake Event /
  Manual Command  │       │ PIN Authorization
                  ▼       │
       ┌────────────────────────┐
       │         SLEEP          │ <── Privacy-first standby
       └──────────┬─────────────┘
                  │       ▲
  Physical Switch │       │ Hardware Power /
  / Secure Wipe   │       │ Cold Boot
                  ▼       │
       ┌────────────────────────┐
       │          OFF           │ <── Zero capture / Air-gapped
       └──────────┬─────────────┘
                  │
  Initiate Export │
  & Key Transfer  │
                  ▼
       ┌────────────────────────┐
       │       MIGRATION        │ <── Encrypted transfer lockdown
       └────────────────────────┘
```

---

## 2. State-by-State Behavior Matrix

| Operating State | Audio Capture & Microphones | Camera & Vision Ingestion | BLE Button & Peripherals | Background Queues & Tasks | Network & Provider Invocations | Visual & Acoustic Indicators |
|---|---|---|---|---|---|---|
| **`ACTIVE`** | **ENABLED** (subject to hardware mute switch). Local wake-word listening. | **PERMITTED** in staged research modes with active LED indicator. | **ACTIVE**. Anti-replay sequence validation enabled. | **RUNNING**. Proactive task evaluation, draft queueing. | **LOCAL ENABLED**. Cloud permitted only under explicit routing policy. | Solid Green status LED; CLI banner `MODE:ACTIVE`. |
| **`SLEEP`** | **HARD PROHIBITED**. Audio ingestion pipeline detached; hardware mute invariant verified. | **DISABLED**. Camera sensors powered off. | **REDUCED POWER**. Listens only for paired emergency/wake button press. | **PAUSED**. No background inference or memory extraction. | **NETWORK BLOCKED**. Zero egress or model calls. | Pulsing Amber status LED; `SLEEP` indicator banner. |
| **`OFF`** | **PHYSICAL AIRGAP**. Power cut to audio ADC. Passive capture impossible. | **POWERED DOWN**. | **DISCONNECTED**. | **HALTED**. All in-memory ring buffers flushed. | **DISCONNECTED**. Zero network interfaces open. | All LEDs dark; hardware mechanical switch in OFF position. |
| **`MIGRATION`** | **DISABLED**. | **DISABLED**. | **DISABLED**. | **FLUSHED & LOCKED**. Database locked in read-only snapshot mode. | **ENCRYPTED TUNNEL ONLY**. TLS-PSK authenticated payload transfer. | Rapid Blue flashing LED; CLI banner `MODE:MIGRATION`. |

---

## 3. Sensor Invariants & Automated Verification

1. **Hardware Mute Invariant**: If the physical mute switch is engaged (`MUTED_HARDWARE`), the system must reject wake-word processing at the driver level, even if the software mode is `ACTIVE`.
2. **Sleep Mode Capture Prevention**: Entering `SLEEP` mode unconditionally unloads audio buffers and terminates active STT threads.
3. **Audit Logging on Transition**: Every transition is recorded in `SQLiteAuditLog` as `AuditEventType.MODE_INDICATOR`.
