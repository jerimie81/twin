"""Deterministic fake calendar connector for sandboxed testing."""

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


class FakeCalendarConnector(BaseConnector):
    """Simulated calendar integration with attendee allowlists and event tracking."""

    def __init__(
        self,
        connector_id: str = "fake-calendar-connector",
        allowlist: Optional[list[str]] = None,
        test_accounts_only: bool = True,
    ) -> None:
        super().__init__(
            connector_id=connector_id,
            kind=ConnectorKind.CALENDAR,
            allowlist=allowlist or ["*@example.com", "*@test.local"],
            test_accounts_only=test_accounts_only,
        )
        self.events: list[dict[str, Any]] = []

    def execute(self, payload: dict[str, Any], idempotency_key: str) -> ConnectorReceipt:
        if self.credential_status != CredentialStatus.ACTIVE:
            raise ConnectorError(
                f"Calendar connector credentials are {self.credential_status.value}.",
                retryable=False,
                status=self.credential_status,
            )

        if idempotency_key in self._execution_history:
            prev = self._execution_history[idempotency_key]
            return ConnectorReceipt(
                receipt_id=f"rcpt_dup_{uuid.uuid4().hex[:8]}",
                connector_id=self.connector_id,
                action_kind="create_calendar_event",
                idempotency_key=idempotency_key,
                status=ExecutionStatus.DUPLICATE,
                recipient=prev.recipient,
                details={"original_receipt_id": prev.receipt_id, "message": "Suppressed duplicate calendar event"},
            )

        attendees = payload.get("attendees", [])
        for att in attendees:
            if not self.is_allowed_target(att):
                raise ConnectorError(
                    f"Attendee '{att}' is not allowed by calendar connector sandbox policy.",
                    retryable=False,
                )

        event_entry = {
            "title": payload.get("title", "Untitled Event"),
            "start_time": payload.get("start_time"),
            "end_time": payload.get("end_time"),
            "timezone": payload.get("timezone", "UTC"),
            "attendees": attendees,
            "description": payload.get("description", ""),
            "idempotency_key": idempotency_key,
        }
        self.events.append(event_entry)

        primary_attendee = attendees[0] if attendees else "self"
        receipt = ConnectorReceipt(
            receipt_id=f"rcpt_{uuid.uuid4().hex[:12]}",
            connector_id=self.connector_id,
            action_kind="create_calendar_event",
            idempotency_key=idempotency_key,
            status=ExecutionStatus.SUCCESS,
            recipient=primary_attendee,
            details={"event_id": f"event_{uuid.uuid4().hex[:8]}", "title": payload.get("title")},
        )
        self._execution_history[idempotency_key] = receipt
        return receipt
