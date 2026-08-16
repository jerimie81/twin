from twin.config.settings import OperatingMode
from twin.perception.types import PrivacyIndicatorState
from twin.perception.wakeword import WakeWordDetector


def test_wakeword_normal_detection():
    detector = WakeWordDetector()
    evt = detector.process_audio("Hey Twin, what is on my calendar?")
    assert evt.detected is True
    assert evt.phrase == "hey twin"
    assert evt.indicator_state == PrivacyIndicatorState.LISTENING

    evt_negative = detector.process_audio("Pass the salt please.")
    assert evt_negative.detected is False
    assert evt_negative.indicator_state == PrivacyIndicatorState.IDLE


def test_wakeword_hardware_mute_invariant():
    detector = WakeWordDetector()
    detector.set_hardware_mute(True)
    assert detector.hardware_mute is True

    # Even with exact wake phrase, detection MUST FAIL when hardware muted
    evt = detector.process_audio("Hey Twin")
    assert evt.detected is False
    assert evt.indicator_state == PrivacyIndicatorState.MUTED_HARDWARE


def test_wakeword_sleep_and_off_modes_prohibit_capture():
    detector = WakeWordDetector()

    # Sleep mode
    detector.set_operating_mode(OperatingMode.SLEEP)
    evt_sleep = detector.process_audio("Hey Twin")
    assert evt_sleep.detected is False
    assert evt_sleep.indicator_state == PrivacyIndicatorState.IDLE

    # Off mode
    detector.set_operating_mode(OperatingMode.OFF)
    evt_off = detector.process_audio("Hey Twin")
    assert evt_off.detected is False
    assert evt_off.indicator_state == PrivacyIndicatorState.IDLE
