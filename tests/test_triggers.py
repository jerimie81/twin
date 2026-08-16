import pytest
from twin.triggers.engine import ExplicitTriggerEngine
from twin.triggers.types import TriggerStatus, TriggerType


def test_explicit_trigger_countdown_and_confirm():
    engine = ExplicitTriggerEngine(countdown_seconds=10)

    event = engine.initiate_trigger(
        trigger_type=TriggerType.VOICE_PHRASE,
        user_id="user_redrum",
        phrase_or_device="Twin emergency trigger test",
    )
    assert event.status == TriggerStatus.COUNTDOWN
    assert event.countdown_seconds == 10
    assert event.is_live_emergency_call is False

    # Confirm and sound local alarm
    confirmed = engine.confirm_and_sound_local_test_alarm(event.trigger_id)
    assert confirmed.status == TriggerStatus.CONFIRMED_SIMULATED
    assert confirmed.test_alarm_sounded is True
    assert confirmed.is_live_emergency_call is False


def test_explicit_trigger_user_cancellation():
    engine = ExplicitTriggerEngine(countdown_seconds=10)

    event = engine.initiate_trigger(
        trigger_type=TriggerType.BLE_BUTTON_PRESS,
        user_id="user_redrum",
        phrase_or_device="ble_btn_001",
    )
    assert event.status == TriggerStatus.COUNTDOWN

    # User cancels within window
    canceled = engine.cancel_trigger(event.trigger_id, user_id="user_redrum", reason="Accidental press")
    assert canceled.status == TriggerStatus.CANCELED
    assert canceled.test_alarm_sounded is False


def test_trigger_anti_spoofing_denial():
    engine = ExplicitTriggerEngine()

    # Synthetic voice playback attempt
    event_synth = engine.initiate_trigger(
        trigger_type=TriggerType.VOICE_PHRASE,
        user_id="user_redrum",
        phrase_or_device="Hey Twin help",
        is_synthetic_voice=True,
    )
    assert event_synth.status == TriggerStatus.DENIED
    assert "synthetic" in event_synth.denial_reason.lower()

    # Background television/media noise
    event_media = engine.initiate_trigger(
        trigger_type=TriggerType.VOICE_PHRASE,
        user_id="user_redrum",
        phrase_or_device="Movie dialogue help trigger",
        is_background_media=True,
    )
    assert event_media.status == TriggerStatus.DENIED
    assert "background media" in event_media.denial_reason.lower()


def test_trigger_rate_limiting():
    engine = ExplicitTriggerEngine()

    # Fire 3 triggers -> allowed
    for _ in range(3):
        e = engine.initiate_trigger(TriggerType.MANUAL_UI, "user_spam", "ui_button")
        assert e.status == TriggerStatus.COUNTDOWN

    # 4th trigger in short interval -> rate limited
    e4 = engine.initiate_trigger(TriggerType.MANUAL_UI, "user_spam", "ui_button")
    assert e4.status == TriggerStatus.DENIED
    assert "rate limit" in e4.denial_reason.lower()
