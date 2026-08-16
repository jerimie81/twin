import pytest
from twin.drafting.engine import DraftingEngine, DraftingError
from twin.drafting.types import DisclosurePolicy, DraftKind


def test_mandatory_ai_disclosure():
    engine = DraftingEngine(default_disclosure_text="[AI ASSISTANT NOTICE]")
    draft = engine.create_draft(
        kind=DraftKind.EMAIL,
        recipient="bob",
        subject="Meeting confirmation",
        body="Confirming our 2pm call.",
        disclosure_policy=DisclosurePolicy.MANDATORY,
    )
    payload = draft.full_payload()
    assert "[AI ASSISTANT NOTICE]" in payload
    assert "Confirming our 2pm call." in payload


def test_custom_ai_disclosure():
    engine = DraftingEngine()
    draft = engine.create_draft(
        kind=DraftKind.MESSAGE,
        recipient="carol",
        body="Hello Carol",
        disclosure_policy=DisclosurePolicy.CUSTOM,
        custom_disclosure="[AI Representative for Redrum]",
    )
    assert "[AI Representative for Redrum]" in draft.full_payload()


def test_prohibit_undisclosed_communication():
    engine = DraftingEngine(default_disclosure_text="")
    with pytest.raises(DraftingError, match="Undisclosed communication is strictly prohibited"):
        engine.create_draft(
            kind=DraftKind.EMAIL,
            recipient="bob",
            body="Sneaky message",
            disclosure_policy=DisclosurePolicy.PROHIBIT_UNDISCLOSED,
            custom_disclosure="",
        )
