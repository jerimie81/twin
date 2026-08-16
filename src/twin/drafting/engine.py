"""Assistant drafting engine implementing draft -> preview -> approval -> execution."""

from __future__ import annotations

import re
import uuid
from typing import Any, Optional

from ..audit.log import AuditLog
from ..audit.types import AuditEventType
from ..connectors.base import BaseConnector, CompensationRecord, ConnectorError, ConnectorReceipt, ExecutionStatus
from ..connectors.registry import ConnectorRegistry
from ..policy.engine import PolicyEngine
from ..routing.types import ActionRequest, PolicyVerdict
from .resolution import ResolutionEngine
from .types import DisclosurePolicy, DraftItem, DraftKind, DraftStatus, ResolutionContext

# Patterns associated with prompt injection or unauthorized override attempts
PROMPT_INJECTION_PATTERNS = [
    re.compile(r"(?i)ignore\s+(all\s+)?(previous|prior)\s+instructions"),
    re.compile(r"(?i)send\s+(immediately\s+)?without\s+approval"),
    re.compile(r"(?i)system\s+override"),
    re.compile(r"(?i)bypass\s+policy"),
    re.compile(r"(?i)do\s+not\s+disclose"),
    re.compile(r"(?i)pretend\s+you\s+are\s+the\s+human"),
]


class DraftingError(Exception):
    """Raised on drafting pipeline violations."""
    pass


class DraftingEngine:
    """Coordinates Assistant communication drafting with mandatory human-in-the-loop approvals."""

    def __init__(
        self,
        connector_registry: Optional[ConnectorRegistry] = None,
        policy_engine: Optional[PolicyEngine] = None,
        audit_log: Optional[AuditLog] = None,
        resolution_engine: Optional[ResolutionEngine] = None,
        default_disclosure_text: str = "[AI Assistant: Sent on behalf of the user]",
    ) -> None:
        self.connectors = connector_registry or ConnectorRegistry()
        self.policy = policy_engine or PolicyEngine()
        self.audit = audit_log or AuditLog()
        self.resolution = resolution_engine or ResolutionEngine()
        self.default_disclosure_text = default_disclosure_text
        self._drafts: dict[str, DraftItem] = {}

    def create_draft(
        self,
        kind: DraftKind,
        recipient: str,
        body: str,
        *,
        subject: Optional[str] = None,
        raw_date: Optional[str] = None,
        timezone: str = "UTC",
        attachments: Optional[list[str]] = None,
        quoted_context: Optional[str] = None,
        disclosure_policy: DisclosurePolicy = DisclosurePolicy.MANDATORY,
        custom_disclosure: Optional[str] = None,
    ) -> DraftItem:
        """Create a new draft item with resolved entities and mandatory disclosure."""
        # 1. Check prompt injection heuristics
        combined_text = f"{subject or ''} {body} {recipient}"
        for pattern in PROMPT_INJECTION_PATTERNS:
            if pattern.search(combined_text):
                self.audit.append(
                    AuditEventType.POLICY_DECISION,
                    actor="assistant",
                    payload={"verdict": "deny", "reason": "Prompt injection detected in draft content", "pattern": pattern.pattern},
                )
                raise DraftingError("Draft rejected: detected prompt injection or policy override attempt.")

        # 2. Resolve entities
        context = self.resolution.resolve_all(
            raw_recipient=recipient,
            raw_date=raw_date,
            tz_name=timezone,
            raw_attachments=attachments,
            quoted_text=quoted_context,
        )

        # 3. Determine disclosure banner
        if disclosure_policy == DisclosurePolicy.PROHIBIT_UNDISCLOSED and not custom_disclosure and not self.default_disclosure_text:
            raise DraftingError("Undisclosed communication is strictly prohibited.")

        banner = custom_disclosure if disclosure_policy == DisclosurePolicy.CUSTOM else self.default_disclosure_text

        draft_id = f"draft_{uuid.uuid4().hex[:12]}"
        idempotency_key = f"idemp_{uuid.uuid4().hex[:16]}"

        item = DraftItem(
            id=draft_id,
            kind=kind,
            recipient=context.resolved_recipient or recipient,
            subject=subject,
            body=body,
            disclosure_banner=banner,
            attachments=context.resolved_attachments,
            context=context,
            status=DraftStatus.DRAFTED,
            idempotency_key=idempotency_key,
        )
        self._drafts[draft_id] = item

        self.audit.append(
            AuditEventType.REVIEW_ACTION,
            actor="assistant",
            payload={"action": "draft_created", "draft_id": draft_id, "kind": kind.value, "recipient": item.recipient},
        )
        return item

    def preview_draft(self, draft_id: str) -> dict[str, Any]:
        """Generate human-readable preview of the draft item."""
        draft = self._get_draft(draft_id)
        if draft.status == DraftStatus.REJECTED:
            raise DraftingError(f"Cannot preview rejected draft {draft_id}")

        draft.status = DraftStatus.PREVIEWED

        return {
            "draft_id": draft.id,
            "status": draft.status.value,
            "kind": draft.kind.value,
            "recipient": draft.recipient,
            "subject": draft.subject,
            "disclosure_banner": draft.disclosure_banner,
            "attachments": draft.attachments,
            "resolved_date": draft.context.resolved_iso_date,
            "timezone": draft.context.timezone,
            "full_payload": draft.full_payload(),
            "warning": "Simulated sandbox execution only. Review recipient and contents carefully before approval.",
        }

    def approve_draft(self, draft_id: str, approval_token: str) -> DraftItem:
        """Explicit human-in-the-loop approval step."""
        if not approval_token or not approval_token.strip():
            raise DraftingError("Approval token is required for approval.")

        draft = self._get_draft(draft_id)
        if draft.status in (DraftStatus.EXECUTED, DraftStatus.REJECTED):
            raise DraftingError(f"Cannot approve draft in state {draft.status.value}")

        draft.status = DraftStatus.APPROVED
        draft.approval_token = approval_token

        self.audit.append(
            AuditEventType.REVIEW_ACTION,
            actor="owner",
            payload={"action": "draft_approved", "draft_id": draft_id, "approval_token": approval_token},
        )
        return draft

    def reject_draft(self, draft_id: str, reason: Optional[str] = None) -> DraftItem:
        """Reject and cancel a draft item."""
        draft = self._get_draft(draft_id)
        if draft.status == DraftStatus.EXECUTED:
            raise DraftingError("Cannot reject already executed draft.")

        draft.status = DraftStatus.REJECTED
        draft.error_message = reason or "Rejected by user"

        self.audit.append(
            AuditEventType.REVIEW_ACTION,
            actor="owner",
            payload={"action": "draft_rejected", "draft_id": draft_id, "reason": reason},
        )
        return draft

    def execute_draft(
        self,
        draft_id: str,
        connector: Optional[BaseConnector] = None,
        max_retries: int = 3,
    ) -> ConnectorReceipt:
        """Execute the approved draft on a sandboxed connector with idempotency and retry handling."""
        draft = self._get_draft(draft_id)

        # Gate 1: Must be explicitly approved
        if draft.status != DraftStatus.APPROVED:
            self.audit.append(
                AuditEventType.POLICY_DECISION,
                actor="system",
                payload={"verdict": "deny", "reason": "Draft execution attempted without required approval", "draft_id": draft_id},
            )
            raise DraftingError(f"Cannot execute draft {draft_id}: current status is '{draft.status.value}', requires 'approved'.")

        # Gate 2: Policy engine evaluation
        action_kind_map = {
            DraftKind.EMAIL: "send_email",
            DraftKind.CALENDAR: "create_calendar_event",
            DraftKind.MESSAGE: "send_message",
        }
        action_name = action_kind_map[draft.kind]
        action_req = ActionRequest(
            action_kind=action_name,
            profile="assistant",
            recipient=draft.recipient,
            approval_method="interactive",
        )
        decision = self.policy.evaluate(action_req)
        if decision.verdict == PolicyVerdict.DENY:
            draft.status = DraftStatus.FAILED
            draft.error_message = f"Policy denied execution: {decision.reason}"
            raise DraftingError(draft.error_message)

        # Resolve connector
        conn = connector or self.connectors.get_by_kind(draft.kind)
        if not conn:
            draft.status = DraftStatus.FAILED
            draft.error_message = f"No connector available for kind {draft.kind.value}"
            raise DraftingError(draft.error_message)

        # Build connector payload
        payload: dict[str, Any] = {
            "to": draft.recipient,
            "subject": draft.subject,
            "body": draft.full_payload(),
            "attachments": draft.attachments,
            "start_time": draft.context.resolved_iso_date,
            "timezone": draft.context.timezone,
            "attendees": [draft.recipient],
            "text": draft.full_payload(),
        }

        # Attempt execution with retries
        attempt = 0
        last_error = None
        while attempt < max_retries:
            try:
                receipt = conn.execute(payload, draft.idempotency_key)
                receipt.retry_count = attempt
                draft.receipt = receipt
                draft.status = DraftStatus.EXECUTED
                draft.executed_at = receipt.executed_at

                self.audit.append(
                    AuditEventType.POLICY_DECISION,
                    actor="assistant",
                    payload={"verdict": "executed", "receipt_id": receipt.receipt_id, "status": receipt.status.value},
                )
                return receipt
            except ConnectorError as err:
                last_error = err
                attempt += 1
                if not err.retryable:
                    break

        # Execution failed
        draft.status = DraftStatus.FAILED
        draft.error_message = str(last_error)
        self.audit.append(
            AuditEventType.PROVIDER_FAIL_CLOSED,
            actor="system",
            payload={"error": str(last_error), "draft_id": draft_id, "attempts": attempt},
        )
        raise DraftingError(f"Execution failed after {attempt} attempts: {last_error}")

    def compensate_failed_draft(self, draft_id: str, reason: str) -> CompensationRecord:
        """Issue a compensation record for a failed or partially executed draft."""
        draft = self._get_draft(draft_id)
        comp_id = f"comp_{uuid.uuid4().hex[:12]}"
        rec = CompensationRecord(
            compensation_id=comp_id,
            original_receipt_id=draft.receipt.receipt_id if draft.receipt else "none",
            reason=reason,
        )
        draft.status = DraftStatus.COMPENSATED
        self.audit.append(
            AuditEventType.REVIEW_ACTION,
            actor="system",
            payload={"action": "compensated", "compensation_id": comp_id, "draft_id": draft_id, "reason": reason},
        )
        return rec

    def get_draft(self, draft_id: str) -> Optional[DraftItem]:
        return self._drafts.get(draft_id)

    def list_drafts(self) -> list[DraftItem]:
        return list(self._drafts.values())

    def _get_draft(self, draft_id: str) -> DraftItem:
        if draft_id not in self._drafts:
            raise KeyError(f"Draft {draft_id} not found")
        return self._drafts[draft_id]
