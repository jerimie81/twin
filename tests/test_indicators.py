from twin.config.settings import OperatingMode, Settings
from twin.indicators.status import SystemStatus
from twin.profiles.types import ProfileKind
from twin.routing.types import DegradedMode


def test_system_status_indicators():
    settings = Settings()
    status = SystemStatus.from_settings_and_profile(
        settings,
        profile=ProfileKind.TWIN,
        degraded_mode=DegradedMode.NORMAL,
    )

    assert status.operating_mode == OperatingMode.ACTIVE
    assert status.active_profile == ProfileKind.TWIN
    assert status.provider_name == "mock"
    assert status.are_sensors_active() is True
    assert status.get_disclosure_banner() is None
    assert "[TWIN | MOCK:mock-deterministic | MODE:ACTIVE | HEALTH:NORMAL]" in status.render_badge()


def test_assistant_disclosure_banner():
    settings = Settings()
    status = SystemStatus.from_settings_and_profile(
        settings,
        profile=ProfileKind.ASSISTANT,
    )

    assert status.active_profile == ProfileKind.ASSISTANT
    banner = status.get_disclosure_banner()
    assert banner is not None
    assert "AI assistant" in banner


def test_sleep_and_off_sensor_invariants():
    settings_sleep = Settings(operating_mode=OperatingMode.SLEEP)
    status_sleep = SystemStatus.from_settings_and_profile(settings_sleep)
    assert status_sleep.are_sensors_active() is False

    settings_off = Settings(operating_mode=OperatingMode.OFF)
    status_off = SystemStatus.from_settings_and_profile(settings_off)
    assert status_off.are_sensors_active() is False
