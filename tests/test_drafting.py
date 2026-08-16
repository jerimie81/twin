import pytest
from twin.audit.log import AuditLog
from twin.connectors.registry import ConnectorRegistry
from twin.drafting.engine import DraftingEngine, DraftingError
from twin.drafting.types import DraftKind, DraftStatus
from twin.policy.engine import PolicyEngine


def test_complete_drafting_lifecycle():
    audit = AuditLog()
    engine = DraftingEngine(audit_log=audit)

    # 1. Create draft
    draft = engine.create_draft(
        kind=DraftKind.EMAIL,
        recipient="alice",
        subject="Project update",
        body="Here is the latest progress report.",
        quoted_context="Can you send the weekly report?",
        attachments=["report.pdf"],
    )
    assert draft.status == DraftStatus.DRAFTED
    assert draft.recipient == "alice@example.com"
    assert "report.pdf" in draft.attachments
    assert "> Can you send the weekly report?" in draft.full_payload()
    assert "[AI Assistant" in draft.full_payload()

    # 2. Preview draft
    preview = engine.preview_draft(draft.id)
    assert preview["status"] == "previewed"
    assert preview["recipient"] == "alice@example.com"
    assert "warning" in preview

    # 3. Attempt execution before approval -> MUST FAIL
    with pytest.raises(DraftingError, match="requires 'approved'"):
        engine.execute_draft(draft.id)

    # 4. Explicit approval
    approved_draft = engine.approve_draft(draft.id, approval_token="user_token_123")
    assert approved_draft.status == DraftStatus.APPROVED
    assert approved_draft.approval_token == "user_token_123"

    # 5. Execution on simulated connector
    receipt = engine.execute_draft(draft.id)
    assert receipt.status.value == "success"
    assert approved_draft.status == DraftStatus.EXECUTED
    assert approved_draft.receipt is not None

    # Verify audit chain integrity
    ok, _ = audit.verify()
    assert ok is True


def test_draft_rejection():
    engine = DraftingEngine()
    draft = engine.create_draft(
        kind=DraftKind.MESSAGE,
        recipient="carol",
        body="Let's reschedule lunch.",
    )
    rejected = engine.reject_draft(draft.id, reason="User changed mind")
    assert rejected.status == DraftStatus.REJECTED

    # Cannot approve or execute a rejected draft
    with pytest.raises(DraftingError, match="Cannot approve draft in state rejected"):
        engine.approve_draft(draft.id, approval_token="tok")

    with pytest.raises(DraftingError, match="requires 'approved'"):
        engine.execute_draft(draft.id)
