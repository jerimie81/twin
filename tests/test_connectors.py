import pytest
from twin.connectors.base import ConnectorError, ConnectorKind, CredentialStatus, ExecutionStatus
from twin.connectors.calendar import FakeCalendarConnector
from twin.connectors.email import FakeEmailConnector
from twin.connectors.message import FakeMessageConnector
from twin.connectors.registry import ConnectorRegistry


def test_email_connector_execution_and_allowlist():
    conn = FakeEmailConnector()
    payload = {"to": "alice@example.com", "subject": "Hello", "body": "Test message"}
    receipt = conn.execute(payload, idempotency_key="key-1")

    assert receipt.status == ExecutionStatus.SUCCESS
    assert receipt.action_kind == "send_email"
    assert receipt.recipient == "alice@example.com"
    assert len(conn.outbox) == 1
    assert conn.outbox[0]["subject"] == "Hello"

    # Idempotent duplicate call returns duplicate receipt without re-sending
    dup_receipt = conn.execute(payload, idempotency_key="key-1")
    assert dup_receipt.status == ExecutionStatus.DUPLICATE
    assert len(conn.outbox) == 1

    # Disallowed non-test recipient is rejected
    with pytest.raises(ConnectorError, match="not allowed by email connector sandbox policy"):
        conn.execute({"to": "real_victim@bank.com", "subject": "Hi"}, idempotency_key="key-2")


def test_calendar_connector_execution():
    conn = FakeCalendarConnector()
    payload = {
        "title": "Sync meeting",
        "start_time": "2026-08-20T14:00:00Z",
        "attendees": ["bob@example.com"],
    }
    receipt = conn.execute(payload, idempotency_key="cal-1")
    assert receipt.status == ExecutionStatus.SUCCESS
    assert receipt.action_kind == "create_calendar_event"
    assert len(conn.events) == 1


def test_message_connector_execution():
    conn = FakeMessageConnector()
    payload = {"to": "+15551234567", "text": "Reminder: Meeting in 10 mins"}
    receipt = conn.execute(payload, idempotency_key="msg-1")
    assert receipt.status == ExecutionStatus.SUCCESS
    assert receipt.recipient == "+15551234567"
    assert len(conn.sent_messages) == 1


def test_connector_credential_revocation_fails_closed():
    conn = FakeEmailConnector()
    conn.revoke_credentials()
    assert conn.credential_status == CredentialStatus.REVOKED

    with pytest.raises(ConnectorError, match="credentials are revoked"):
        conn.execute({"to": "alice@example.com", "subject": "Hi"}, idempotency_key="key-rev")

    # Restore and verify it works
    conn.restore_credentials()
    receipt = conn.execute({"to": "alice@example.com", "subject": "Hi"}, idempotency_key="key-restored")
    assert receipt.status == ExecutionStatus.SUCCESS


def test_connector_registry_discovery():
    registry = ConnectorRegistry()
    email_conn = registry.get_by_kind(ConnectorKind.EMAIL)
    assert email_conn is not None
    assert isinstance(email_conn, FakeEmailConnector)

    cal_conn = registry.get_by_kind(ConnectorKind.CALENDAR)
    assert isinstance(cal_conn, FakeCalendarConnector)

    msg_conn = registry.get_by_kind(ConnectorKind.MESSAGE)
    assert isinstance(msg_conn, FakeMessageConnector)

    all_conns = registry.list_all()
    assert len(all_conns) == 3
