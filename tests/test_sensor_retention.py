from datetime import datetime, timedelta, timezone
from twin.perception.retention import SensorRetentionManager


def test_sensor_buffer_minimization_and_expiry():
    mgr = SensorRetentionManager(default_ttl_hours=1)
    item = mgr.buffer_item("audio_mic", "extracted_freq_peaks_summary")

    assert item.raw_payload_cleared is True
    assert mgr.count_active() == 1

    # Not expired yet
    purged = mgr.purge_expired()
    assert purged == 0
    assert mgr.count_active() == 1

    # Simulate 2 hours later
    future_time = datetime.now(timezone.utc) + timedelta(hours=2)
    purged_count = mgr.purge_expired(current_time=future_time)
    assert purged_count == 1
    assert mgr.count_active() == 0


def test_sensor_deletion_verification():
    mgr = SensorRetentionManager()
    item = mgr.buffer_item("ble_button", "single_press_event")
    assert mgr.verify_deletion(item.item_id) is False

    # Delete
    mgr.delete_item(item.item_id)

    # Verification confirms item is absent with zero residue
    assert mgr.verify_deletion(item.item_id) is True
