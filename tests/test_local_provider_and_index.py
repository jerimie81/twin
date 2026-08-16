import pytest
from twin.memory.types import (
    MemoryRecord,
    ObservedOrInferred,
    ProfileScope,
    Sensitivity,
)
from twin.memory.vector_index import LocalMemoryIndex
from twin.providers.base import FailureKind, ProviderFailure
from twin.providers.local import LocalProvider


def test_local_provider_unconfigured_fails_closed():
    provider = LocalProvider(endpoint=None)
    with pytest.raises(ProviderFailure) as exc_info:
        provider.generate("Hello local model")
    assert exc_info.value.kind == FailureKind.NOT_CONFIGURED
    assert exc_info.value.retryable is False


def test_local_provider_connection_failure():
    # Attempting unreachable local port fails with NETWORK
    provider = LocalProvider(endpoint="http://127.0.0.1:59999", timeout_seconds=0.5)
    with pytest.raises(ProviderFailure) as exc_info:
        provider.generate("Hello local model")
    assert exc_info.value.kind == FailureKind.NETWORK
    assert exc_info.value.retryable is True


def test_local_memory_bm25_index():
    index = LocalMemoryIndex()

    rec1 = MemoryRecord(
        id="mem-idx-1",
        subject="Favorite Coffee",
        value="User drinks dark roast Colombian coffee with oat milk",
        context="Kitchen chat",
        source_type="conversation",
        source_ref="conv-1",
        observed_or_inferred=ObservedOrInferred.OBSERVED,
        profile_scope=ProfileScope.TWIN,
        sensitivity=Sensitivity.INTERNAL,
        consent_scope="owner",
        confidence=0.95,
    )
    rec2 = MemoryRecord(
        id="mem-idx-2",
        subject="Project Twin",
        value="Building privacy-first personal assistant with local control plane",
        context="Dev notes",
        source_type="user_statement",
        source_ref="file-1",
        observed_or_inferred=ObservedOrInferred.OBSERVED,
        profile_scope=ProfileScope.TWIN,
        sensitivity=Sensitivity.INTERNAL,
        consent_scope="owner",
        confidence=1.0,
    )

    index.index_all([rec1, rec2])

    results = index.search("Colombian coffee oat milk", top_k=2)
    assert len(results) >= 1
    assert results[0][0].id == "mem-idx-1"
    assert results[0][1] > 0.0

    twin_results = index.search("privacy control plane assistant", top_k=2)
    assert len(twin_results) >= 1
    assert twin_results[0][0].id == "mem-idx-2"
