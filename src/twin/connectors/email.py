"""Deterministic fake email connector for sandboxed testing."""

from __future__ import annotations

import uuid
from typing import Any, Optional

from .base import (
    BaseConnector,
    ConnectorError,
    ConnectorKind,
    ConnectorReceipt,
    CredentialStatus,
    ExecutionStatus,
)


class FakeEmailConnector(BaseConnector):
    """Simulated email sender with allowlist and test account safeguards."""

    def __init__(
        self,
        connector_id: str = "fake-email-connector",
        allowlist: Optional[list[str]] = None,
        test_accounts_only: bool = True,
    ) -> None:
        super().__init__(
            connector_id=connector_id,
            kind=ConnectorKind.EMAIL,
            allowlist=allowlist or ["*@example.com", "*@test.local"],
            test_accounts_only=test_accounts_only,
        )
        self.outbox: list[dict[str, Any]] = []

    def execute(self, payload: dict[str, Any], idempotency_key: str) -> ConnectorReceipt:
        # 1. Check credential validity
        if self.credential_status != CredentialStatus.ACTIVE:
            raise ConnectorError(
                f"Email connector credentials are {self.credential_status.value}.",
                retryable=False,
                status=self.credential_status,
            )

        # 2. Check duplicate / idempotency
        if idempotency_key in self._execution_history:
            prev = self._execution_history[idempotency_key]
            return ConnectorReceipt(
                receipt_id=f"rcpt_dup_{uuid.uuid4().hex[:8]}",
                connector_id=self.connector_id,
                action_kind="send_email",
                idempotency_key=idempotency_key,
                status=ExecutionStatus.DUPLICATE,
                recipient=prev.recipient,
                details={"original_receipt_id": prev.receipt_id, "message": "Suppressed duplicate execution"},
            )

        recipient = payload.get("to")
        if not recipient:
            raise ConnectorError("Missing email recipient ('to').", retryable=False)

        # 3. Check allowlist / test-only restrictions
        if not self.is_allowed_target(recipient):
            raise ConnectorError(
                f"Recipient '{recipient}' is not allowed by email connector sandbox policy.",
                retryable=False,
            )

        # 4. Simulate delivery
        simulated_message = {
            "to": recipient,
            "subject": payload.get("subject", ""),
            "body": payload.get("body", ""),
            "attachments": payload.get("attachments", []),
            "headers": payload.get("headers", {}),
            "idempotency_key": idempotency_key,
        }
        self.outbox.append(simulated_message)

        receipt = ConnectorReceipt(
            receipt_id=f"rcpt_{uuid.uuid4().hex[:12]}",
            connector_id=self.connector_id,
            action_kind="send_email",
            idempotency_key=idempotency_key,
            status=ExecutionStatus.SUCCESS,
            recipient=recipient,
            details={"message_id": f"<sim_{uuid.uuid4().hex[:8]}@test.local>", "subject": payload.get("subject")},
        )
        self._execution_history[idempotency_key] = receipt
        return receipt
