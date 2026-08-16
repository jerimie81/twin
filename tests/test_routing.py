from twin.config.settings import ProviderSettings, Settings
from twin.memory.types import DataClass
from twin.routing.engine import evaluate_routing, redact_sensitive_text
from twin.routing.types import DegradedMode, RoutingRequest, RoutingVerdict


def test_routing_local_provider_always_allowed():
    req = RoutingRequest(
        profile="twin",
        data_class=DataClass.LOCAL_ONLY,
        provider="local",
        cloud_routing_enabled=False,
    )
    decision = evaluate_routing(req)
    assert decision.verdict == RoutingVerdict.ALLOW
    assert decision.redaction_applied is False


def test_routing_cloud_denied_when_cloud_routing_disabled():
    req = RoutingRequest(
        profile="twin",
        data_class=DataClass.CLOUD_ALLOWED,
        provider="cloud",
        cloud_routing_enabled=False,
    )
    decision = evaluate_routing(req)
    assert decision.verdict == RoutingVerdict.DENY
    assert "not authorized" in decision.reason.lower()


def test_routing_cloud_denied_for_local_only_data():
    # Even if cloud_routing_enabled is True, LOCAL_ONLY data can NEVER leave the local boundary
    req = RoutingRequest(
        profile="twin",
        data_class=DataClass.LOCAL_ONLY,
        provider="cloud",
        cloud_routing_enabled=True,
    )
    decision = evaluate_routing(req)
    assert decision.verdict == RoutingVerdict.DENY
    assert "LOCAL_ONLY" in decision.reason


def test_routing_cloud_requires_redaction_for_redactable_data():
    req = RoutingRequest(
        profile="twin",
        data_class=DataClass.REDACTABLE,
        provider="cloud",
        cloud_routing_enabled=True,
    )
    decision = evaluate_routing(req)
    assert decision.verdict == RoutingVerdict.REDACT
    assert decision.redaction_applied is True


def test_routing_cloud_allowed_for_cloud_allowed_data():
    req = RoutingRequest(
        profile="assistant",
        data_class=DataClass.CLOUD_ALLOWED,
        provider="cloud",
        cloud_routing_enabled=True,
    )
    decision = evaluate_routing(req)
    assert decision.verdict == RoutingVerdict.ALLOW
    assert decision.redaction_applied is False


def test_routing_policy_lockdown_denies_all():
    req = RoutingRequest(
        profile="twin",
        data_class=DataClass.LOCAL_ONLY,
        provider="mock",
        degraded_mode=DegradedMode.POLICY_LOCKDOWN,
    )
    decision = evaluate_routing(req)
    assert decision.verdict == RoutingVerdict.DENY
    assert "lockdown" in decision.reason.lower()


def test_redact_sensitive_text():
    sample = (
        "Contact me at alice@example.com or 555-123-4567. "
        "Bearer secret_token_1234567890abcdef. "
        "SSN is 123-45-6789."
    )
    redacted = redact_sensitive_text(sample)
    assert "alice@example.com" not in redacted
    assert "[REDACTED_EMAIL]" in redacted
    assert "555-123-4567" not in redacted
    assert "[REDACTED_PHONE]" in redacted
    assert "secret_token_1234567890abcdef" not in redacted
    assert "[REDACTED_SECRET]" in redacted
    assert "123-45-6789" not in redacted
    assert "[REDACTED_IDENTIFIER]" in redacted
