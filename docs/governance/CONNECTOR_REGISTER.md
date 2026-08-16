# Project Twin: Connector & External Dependency Register

**Document Version:** 1.0.0  
**Effective Date:** 2026-08-16  
**Status:** Approved & Formally Recorded

---

## 1. Registered Sandboxed Connectors

All external integrations in Project Twin are governed by this dependency register. During research and prototype phases, all connectors are deterministic test simulations that strictly prohibit real socket connections to production services.

| Connector ID | Category | Permitted Scope | Sandbox Constraints & Allowlists | Quota & Rate Limit | Revocation Behavior | Outage & Fail-Closed Behavior |
|---|---|---|---|---|---|---|
| `fake_email` | Outbound Email | Compose and stage email messages to verified test recipients. | Allowlists: `*@example.com`, `*@test.local`. Live SMTP ports disabled. | Max 10 drafts/minute; burst limit 3. | Calls `revoke_credentials()`; all subsequent send attempts raise `ConnectorError(status=REVOKED)`. | Fails closed; writes compensation record `compensate_failed_draft`. |
| `fake_calendar` | Scheduling | Create, update, and query simulated calendar events. | Allowlists: `test-*`, `sandbox-*` calendar IDs. No CalDAV/Google Calendar live sync. | Max 30 queries/minute. | Credential revocation immediately disables scheduling actions. | Fails closed; returns empty list / cached local events. |
| `fake_message` | SMS / Chat | Compose text chat drafts with required AI disclosure. | Allowlists: `+1555*` (North American test range). Real SMS gateways blocked. | Max 5 drafts/minute. | Revocation disables dispatch pipeline. | Fails closed; message remains in `DRAFT` state for manual retry. |

---

## 2. Dependency Replacement & Vendor Neutrality Path

1. **Provider Independence**:
   - The inference dependency interface (`Provider`) allows zero-code switching between `MockProvider`, `LocalProvider` (Ollama/Llama.cpp), and any compliant cloud REST adapter via `twin.providers.factory.build()`.
2. **Storage Independence**:
   - The storage layer (`SQLiteMemoryStore`, `SQLiteAuditLog`) relies strictly on standard ANSI SQL / SQLite 3.35+, allowing straightforward migration to PostgreSQL or embedded RocksDB/DuckDB if required.
3. **No Closed Proprietary SDKs**:
   - Zero hard dependencies on vendor-specific cloud frameworks, closed AI libraries, or proprietary biometric stacks.
