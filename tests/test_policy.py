from twin.config.settings import PolicySettings, Settings
from twin.policy.engine import APPROVAL_REQUIRED_ACTIONS, PROHIBITED_ACTIONS, PolicyEngine
from twin.routing.types import ActionRequest, DegradedMode, PolicyVerdict


def test_prohibited_actions_are_unconditionally_denied():
    engine = PolicyEngine()
    for action in PROHIBITED_ACTIONS:
        req = ActionRequest(action_kind=action, profile="assistant")
        decision = engine.evaluate(req)
        assert decision.verdict == PolicyVerdict.DENY
        assert "permanently prohibited" in decision.reason


def test_approval_required_actions():
    engine = PolicyEngine()
    for action in APPROVAL_REQUIRED_ACTIONS:
        req = ActionRequest(action_kind=action, profile="assistant")
        decision = engine.evaluate(req)
        assert decision.verdict == PolicyVerdict.REQUIRE_APPROVAL
        assert decision.idempotency_key is not None


def test_policy_lockdown_denies_actions():
    engine = PolicyEngine()
    req = ActionRequest(
        action_kind="read_data",
        profile="twin",
        degraded_mode=DegradedMode.POLICY_LOCKDOWN,
    )
    decision = engine.evaluate(req)
    assert decision.verdict == PolicyVerdict.DENY


def test_provider_failure_fails_closed():
    engine = PolicyEngine(Settings(policy=PolicySettings(fail_closed=True)))
    req = ActionRequest(
        action_kind="read_data",
        profile="twin",
        degraded_mode=DegradedMode.PROVIDER_FAILURE,
    )
    decision = engine.evaluate(req)
    assert decision.verdict == PolicyVerdict.DENY
