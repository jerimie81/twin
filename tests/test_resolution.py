import pytest
from twin.drafting.resolution import ResolutionEngine, ResolutionError


def test_recipient_resolution():
    engine = ResolutionEngine()
    assert engine.resolve_recipient("alice") == "alice@example.com"
    assert engine.resolve_recipient("bob") == "bob@example.com"
    assert engine.resolve_recipient("carol") == "+15551234567"
    assert engine.resolve_recipient("direct@example.com") == "direct@example.com"

    with pytest.raises(ResolutionError, match="Unable to resolve recipient alias"):
        engine.resolve_recipient("unknown_alias_without_at")

    with pytest.raises(ResolutionError, match="Recipient cannot be empty"):
        engine.resolve_recipient("   ")


def test_date_and_timezone_resolution():
    engine = ResolutionEngine()
    iso_str, tz = engine.resolve_date_and_timezone("2026-08-25T15:00:00", "America/New_York")
    assert "2026-08-25" in iso_str
    assert tz == "America/New_York"

    with pytest.raises(ResolutionError, match="Unable to resolve date format"):
        engine.resolve_date_and_timezone("not a real date string")


def test_attachment_resolution():
    engine = ResolutionEngine()
    res = engine.resolve_attachments(["document.pdf", "data.csv", "image.png"])
    assert len(res) == 3

    with pytest.raises(ResolutionError, match="unsupported extension"):
        engine.resolve_attachments(["malicious.exe"])


def test_quote_formatting():
    engine = ResolutionEngine()
    formatted = engine.format_quote("Line 1\nLine 2")
    assert formatted == "> Line 1\n> Line 2"
    assert engine.format_quote(None) is None
