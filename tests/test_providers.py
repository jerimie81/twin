import pytest
from twin.providers.base import FailureKind, ProviderFailure
from twin.providers.cloud import CloudProvider
from twin.providers.factory import build, build_mock, list_available
from twin.providers.hybrid import HybridProvider
from twin.providers.local import LocalProvider
from twin.providers.mock import MockProvider
from twin.config.settings import ProviderSettings, Settings


def test_mock_provider():
    provider = MockProvider()
    assert provider.name == "mock"
    result = provider.generate("Test prompt")
    assert result["status"] == "success"
    assert "[mock] Received 11 chars: Test prompt" == result["content"]
    assert result["metadata"]["offline"] is True

    # Test typed response helper
    resp = provider.as_response("Hello")
    assert resp.provider == "mock"
    assert resp.content == "[mock] Received 5 chars: Hello"

    # Test stream
    stream_chunks = list(provider.stream("Stream test"))
    assert len(stream_chunks) == 1
    assert "Stream test" in stream_chunks[0]


def test_mock_provider_failure_injection():
    provider = MockProvider()
    provider.inject_failure(
        ProviderFailure(kind=FailureKind.TIMEOUT, message="Simulated timeout", retryable=True)
    )
    with pytest.raises(ProviderFailure) as exc_info:
        provider.generate("fail please")
    assert exc_info.value.kind == FailureKind.TIMEOUT
    assert exc_info.value.retryable is True

    # Failure is one-shot: next call succeeds
    result = provider.generate("next call")
    assert result["status"] == "success"


def test_stub_providers_fail_closed():
    local = LocalProvider()
    with pytest.raises(ProviderFailure) as exc_info:
        local.generate("test")
    assert exc_info.value.kind == FailureKind.NOT_CONFIGURED

    cloud = CloudProvider()
    with pytest.raises(ProviderFailure) as exc_info:
        cloud.generate("test")
    assert exc_info.value.kind == FailureKind.NOT_CONFIGURED

    hybrid = HybridProvider()
    with pytest.raises(ProviderFailure) as exc_info:
        hybrid.generate("test")
    assert exc_info.value.kind == FailureKind.NOT_CONFIGURED


def test_provider_factory():
    assert "mock" in list_available()
    assert "local" in list_available()
    assert "cloud" in list_available()
    assert "hybrid" in list_available()

    settings = Settings(provider=ProviderSettings(name="mock"))
    provider = build(settings)
    assert isinstance(provider, MockProvider)

    mock_direct = build_mock()
    assert isinstance(mock_direct, MockProvider)

    with pytest.raises(ValueError, match="Unknown provider"):
        invalid_settings = Settings(provider=ProviderSettings(name="nonexistent"))
        build(invalid_settings)
