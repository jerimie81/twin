import pytest
from twin.connectors.base import BaseConnector, ConnectorError, ConnectorKind, ConnectorReceipt, ExecutionStatus
from twin.drafting.engine import DraftingEngine, DraftingError
from twin.drafting.types import DraftKind, DraftStatus


class FlakyConnector(BaseConnector):
    """Fails with retryable error N times before succeeding."""

    def __init__(self, fail_times: int = 2) -> None:
        super().__init__(connector_id="flaky", kind=ConnectorKind.EMAIL)
        self.fail_times = fail_times
        self.attempts = 0

    def execute(self, payload, idempotency_key):
        self.attempts += 1
        if self.attempts <= self.fail_times:
            raise ConnectorError(f"Transient network error attempt {self.attempts}", retryable=True)
        return ConnectorReceipt(
            receipt_id="rcpt_flaky_ok",
            connector_id=self.connector_id,
            action_kind="send_email",
            idempotency_key=idempotency_key,
            status=ExecutionStatus.SUCCESS,
            recipient=payload.get("to"),
        )


def test_retry_handling_on_transient_error():
    flaky = FlakyConnector(fail_times=2)
    engine = DraftingEngine()
    draft = engine.create_draft(kind=DraftKind.EMAIL, recipient="alice", body="Hi")
    engine.approve_draft(draft.id, "token-1")

    # Should succeed on 3rd attempt
    receipt = engine.execute_draft(draft.id, connector=flaky, max_retries=3)
    assert receipt.status == ExecutionStatus.SUCCESS
    assert flaky.attempts == 3


def test_retry_exhaustion_fails_safely():
    flaky = FlakyConnector(fail_times=5)
    engine = DraftingEngine()
    draft = engine.create_draft(kind=DraftKind.EMAIL, recipient="alice", body="Hi")
    engine.approve_draft(draft.id, "token-1")

    with pytest.raises(DraftingError, match="Execution failed after 3 attempts"):
        engine.execute_draft(draft.id, connector=flaky, max_retries=3)
    assert draft.status == DraftStatus.FAILED


def test_compensation_recording():
    engine = DraftingEngine()
    draft = engine.create_draft(kind=DraftKind.CALENDAR, recipient="alice", body="Meeting")
    engine.approve_draft(draft.id, "token-1")
    engine.execute_draft(draft.id)

    comp = engine.compensate_failed_draft(draft.id, reason="Attendee unavailable, meeting canceled")
    assert comp.compensation_id.startswith("comp_")
    assert comp.original_receipt_id == draft.receipt.receipt_id
    assert draft.status == DraftStatus.COMPENSATED
