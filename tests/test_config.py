import os
from pathlib import Path
from twin.config.settings import OperatingMode, PolicySettings, ProviderSettings, Settings, StorageSettings


def test_default_settings_are_offline_and_safe():
    settings = Settings()
    assert settings.operating_mode == OperatingMode.ACTIVE
    assert settings.provider.name == "mock"
    assert settings.provider.model == "mock-deterministic"
    assert settings.provider.cloud_routing_enabled is False
    assert settings.provider.cloud_api_key is None
    assert settings.policy.require_approval_for_external is True
    assert settings.policy.fail_closed is True


def test_settings_from_env(monkeypatch):
    monkeypatch.setenv("TWIN_PROVIDER", "cloud")
    monkeypatch.setenv("TWIN_MODEL", "gpt-4o")
    monkeypatch.setenv("TWIN_CLOUD_API_KEY", "secret-key-123456789")
    monkeypatch.setenv("TWIN_CLOUD_ROUTING_ENABLED", "1")
    monkeypatch.setenv("TWIN_OPERATING_MODE", "sleep")
    monkeypatch.setenv("TWIN_DATA_DIR", "/tmp/twin_test_data")

    settings = Settings.from_env()
    assert settings.provider.name == "cloud"
    assert settings.provider.model == "gpt-4o"
    assert settings.provider.cloud_api_key == "secret-key-123456789"
    assert settings.provider.cloud_routing_enabled is True
    assert settings.operating_mode == OperatingMode.SLEEP
    assert settings.storage.data_dir == Path("/tmp/twin_test_data")
