"""Deterministic fake message connector (SMS/chat) for sandboxed testing."""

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


class FakeMessageConnector(BaseConnector):
    """Simulated messaging connector for SMS and instant messages."""

    def __init__(
        self,
        connector_id: str = "fake-message-connector",
        allowlist: Optional[list[str]] = None,
        test_accounts_only: bool = True,
    ) -> None:
        super().__init__(
            connector_id=connector_id,
            kind=ConnectorKind.MESSAGE,
            allowlist=allowlist or ["+1555*", "test-*"],
            test_accounts_only=test_accounts_only,
        )
        self.sent_messages: list[dict[str, Any]] = []

    def execute(self, payload: dict[str, Any], idempotency_key: str) -> ConnectorReceipt:
        if self.credential_status != CredentialStatus.ACTIVE:
            raise ConnectorError(
                f"Message connector credentials are {self.credential_status.value}.",
                retryable=False,
                status=self.credential_status,
            )

        if idempotency_key in self._execution_history:
            prev = self._execution_history[idempotency_key]
            return ConnectorReceipt(
                receipt_id=f"rcpt_dup_{uuid.uuid4().hex[:8]}",
                connector_id=self.connector_id,
                action_kind="send_message",
                idempotency_key=idempotency_key,
                status=ExecutionStatus.DUPLICATE,
                recipient=prev.recipient,
                details={"original_receipt_id": prev.receipt_id, "message": "Suppressed duplicate message"},
            )

        recipient = payload.get("to")
        if not recipient:
            raise ConnectorError("Missing message recipient ('to').", retryable=False)

        if not self.is_allowed_target(recipient):
            raise ConnectorError(
                f"Recipient '{recipient}' is not allowed by message connector sandbox policy.",
                retryable=False,
            )

        msg_entry = {
            "to": recipient,
            "text": payload.get("text", ""),
            "idempotency_key": idempotency_key,
        }
        self.sent_messages.append(msg_entry)

        receipt = ConnectorReceipt(
            receipt_id=f"rcpt_{uuid.uuid4().hex[:12]}",
            connector_id=self.connector_id,
            action_kind="send_message",
            idempotency_key=idempotency_key,
            status=ExecutionStatus.SUCCESS,
            recipient=recipient,
            details={"sms_id": f"sms_{uuid.uuid4().hex[:8]}"},
        )
        self._execution_history[idempotency_key] = receipt
        return receipt
