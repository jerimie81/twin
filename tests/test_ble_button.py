from twin.perception.ble_button import BLEButtonManager
from twin.perception.types import BLEButtonEvent, ButtonEventKind


def test_ble_button_pairing_and_events():
    mgr = BLEButtonManager()
    mgr.pair_device("btn-001", "owner-redrum")

    event = BLEButtonEvent(
        event_id="evt-1",
        device_id="btn-001",
        owner_id="owner-redrum",
        event_kind=ButtonEventKind.SINGLE_PRESS,
        sequence_number=1,
        battery_percentage=90,
        nonce="nonce_1001",
    )
    ok, msg = mgr.process_event(event)
    assert ok is True
    assert "accepted" in msg


def test_ble_button_unpaired_rejected():
    mgr = BLEButtonManager()
    event = BLEButtonEvent(
        event_id="evt-2",
        device_id="btn-unknown",
        owner_id="owner-redrum",
        event_kind=ButtonEventKind.SINGLE_PRESS,
        sequence_number=1,
        battery_percentage=100,
        nonce="nonce_1002",
    )
    ok, msg = mgr.process_event(event)
    assert ok is False
    assert "not paired" in msg


def test_ble_button_anti_replay_sequence():
    mgr = BLEButtonManager()
    mgr.pair_device("btn-001", "owner-redrum")

    e1 = BLEButtonEvent(
        event_id="evt-1", device_id="btn-001", owner_id="owner-redrum",
        event_kind=ButtonEventKind.SINGLE_PRESS, sequence_number=10, battery_percentage=90, nonce="nonce_a"
    )
    ok1, _ = mgr.process_event(e1)
    assert ok1 is True

    # Replayed event with lower sequence number must be rejected
    e2_replay = BLEButtonEvent(
        event_id="evt-2", device_id="btn-001", owner_id="owner-redrum",
        event_kind=ButtonEventKind.SINGLE_PRESS, sequence_number=5, battery_percentage=90, nonce="nonce_b"
    )
    ok2, msg2 = mgr.process_event(e2_replay)
    assert ok2 is False
    assert "replay detected" in msg2


def test_ble_button_duplicate_nonce_rejected():
    mgr = BLEButtonManager()
    mgr.pair_device("btn-001", "owner-redrum")

    e1 = BLEButtonEvent(
        event_id="evt-1", device_id="btn-001", owner_id="owner-redrum",
        event_kind=ButtonEventKind.SINGLE_PRESS, sequence_number=1, battery_percentage=90, nonce="nonce_dup"
    )
    mgr.process_event(e1)

    e2 = BLEButtonEvent(
        event_id="evt-2", device_id="btn-001", owner_id="owner-redrum",
        event_kind=ButtonEventKind.SINGLE_PRESS, sequence_number=2, battery_percentage=90, nonce="nonce_dup"
    )
    ok2, msg2 = mgr.process_event(e2)
    assert ok2 is False
    assert "duplicate nonce" in msg2


def test_ble_button_low_battery_warning():
    mgr = BLEButtonManager()
    mgr.pair_device("btn-001", "owner-redrum")

    e_low = BLEButtonEvent(
        event_id="evt-3", device_id="btn-001", owner_id="owner-redrum",
        event_kind=ButtonEventKind.BATTERY_LOW, sequence_number=1, battery_percentage=10, nonce="nonce_low"
    )
    ok, msg = mgr.process_event(e_low)
    assert ok is True
    assert "WARNING: battery critically low" in msg
