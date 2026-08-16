from twin.audit.log import AuditLog
from twin.audit.types import AuditEventType


def test_audit_log_append_and_verify():
    log = AuditLog()
    e1 = log.append(AuditEventType.PROVIDER_CALL, provider="mock", payload={"prompt": "hi"})
    e2 = log.append(AuditEventType.ROUTING_DECISION, payload={"verdict": "allow"})
    e3 = log.append(AuditEventType.MEMORY_PROPOSED, payload={"subject": "coffee"})

    assert len(log.events) == 3
    assert e1.prev_hash == "0" * 64
    assert e2.prev_hash == e1.hash
    assert e3.prev_hash == e2.hash

    ok, err = log.verify()
    assert ok is True
    assert err is None


def test_audit_log_tamper_detection():
    log = AuditLog()
    log.append(AuditEventType.PROVIDER_CALL, payload={"data": "original"})
    log.append(AuditEventType.POLICY_DECISION, payload={"data": "step2"})

    # Tamper with an event payload
    log.events[0].payload["data"] = "tampered"
    # Or modify the internal list
    log._events[0].payload["data"] = "tampered"

    ok, err = log.verify()
    assert ok is False
    assert "chain broken" in err


def test_audit_log_filtering():
    log = AuditLog()
    log.append(AuditEventType.PROVIDER_CALL, actor="user", profile="twin")
    log.append(AuditEventType.MEMORY_PROPOSED, actor="twin", profile="twin")
    log.append(AuditEventType.PROVIDER_CALL, actor="system", profile="assistant")

    calls = list(log.filter(event_type=AuditEventType.PROVIDER_CALL))
    assert len(calls) == 2

    twin_events = list(log.filter(profile="twin"))
    assert len(twin_events) == 2
