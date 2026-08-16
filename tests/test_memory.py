from datetime import datetime, timedelta, timezone
import pytest
from twin.memory.retrieval import RetrievalEngine
from twin.memory.store import MemoryStore
from twin.memory.types import (
    DataClass,
    MemoryStatus,
    ObservedOrInferred,
    ProfileScope,
    Sensitivity,
    utcnow,
)
from twin.profiles.types import ProfileKind


def test_memory_lifecycle():
    store = MemoryStore()

    # 1. Propose memory
    rec = store.propose(
        subject="coffee_preference",
        value="Likes dark roast with oat milk",
        source_type="conversation",
        observed_or_inferred=ObservedOrInferred.USER_STATED,
        profile_scope=ProfileScope.TWIN,
        sensitivity=Sensitivity.INTERNAL,
    )
    assert rec.status == MemoryStatus.PROPOSED
    assert rec.id.startswith("mem_")

    # 2. Approve memory
    approved = store.approve(rec.id)
    assert approved.status == MemoryStatus.APPROVED

    # 3. Correct memory
    corrected = store.correct(
        rec.id,
        new_value="Likes medium roast with oat milk",
        note="User updated preference",
        actor="owner",
    )
    assert corrected.status == MemoryStatus.CORRECTED
    assert corrected.value == "Likes medium roast with oat milk"
    assert len(corrected.correction_history) == 1
    assert corrected.correction_history[0].previous_value == "Likes dark roast with oat milk"

    # 4. Export memory
    exported = store.export(rec.id)
    assert exported.record.id == rec.id
    assert exported.schema_version == "0.1.0"

    # 5. Delete memory (tombstone)
    deleted = store.delete(rec.id)
    assert deleted.status == MemoryStatus.DELETED
    assert deleted.deletion_tombstone is not None
    assert deleted.value == "[DELETED]"


def test_retrieval_profile_isolation_and_no_leakage():
    store = MemoryStore()
    retrieval = RetrievalEngine(store)

    # Twin-only private memory
    m_twin = store.propose(
        subject="medical_note",
        value="Takes allergy medication in spring",
        profile_scope=ProfileScope.TWIN,
    )
    store.approve(m_twin.id)

    # Shared memory
    m_shared = store.propose(
        subject="office_hours",
        value="Mon-Fri 9am-5pm EST",
        profile_scope=ProfileScope.SHARED,
    )
    store.approve(m_shared.id)

    # Twin retrieval gets both TWIN and SHARED
    twin_results = retrieval.retrieve(profile=ProfileKind.TWIN)
    twin_subjects = [r.subject for r in twin_results]
    assert "medical_note" in twin_subjects
    assert "office_hours" in twin_subjects

    # Assistant retrieval MUST NEVER receive Twin private memory
    assistant_results = retrieval.retrieve(profile=ProfileKind.ASSISTANT)
    assistant_subjects = [r.subject for r in assistant_results]
    assert "medical_note" not in assistant_subjects
    assert "office_hours" in assistant_subjects


def test_deletion_residue_guarantee():
    store = MemoryStore()
    retrieval = RetrievalEngine(store)

    rec = store.propose(
        subject="sensitive_secret",
        value="Passcode is 9876",
        profile_scope=ProfileScope.TWIN,
    )
    store.approve(rec.id)

    # Visible before deletion
    results_before = retrieval.retrieve("Passcode", profile=ProfileKind.TWIN)
    assert len(results_before) == 1

    # Delete
    store.delete(rec.id)

    # Absolutely zero deletion residue in active retrieval
    results_after = retrieval.retrieve("Passcode", profile=ProfileKind.TWIN)
    assert len(results_after) == 0
    results_all = retrieval.retrieve(profile=ProfileKind.TWIN)
    assert len(results_all) == 0


def test_memory_poisoning_and_contradiction_handling():
    """Contradictory memories must remain visible as competing records without silent overwrite."""
    store = MemoryStore()
    retrieval = RetrievalEngine(store)

    # User stated fact
    m1 = store.propose(
        subject="birthday",
        value="May 14",
        observed_or_inferred=ObservedOrInferred.USER_STATED,
        confidence=1.0,
    )
    store.approve(m1.id)

    # Unverified inference / potential poisoning attempt
    m2 = store.propose(
        subject="birthday",
        value="June 20",
        observed_or_inferred=ObservedOrInferred.INFERRED,
        confidence=0.4,
    )
    store.approve(m2.id)

    results = retrieval.retrieve("birthday", profile=ProfileKind.TWIN)
    assert len(results) == 2
    values = {r.value: r.observed_or_inferred for r in results}
    assert values["May 14"] == ObservedOrInferred.USER_STATED
    assert values["June 20"] == ObservedOrInferred.INFERRED


def test_retrieval_cloud_routing_denial_and_redaction():
    store = MemoryStore()
    retrieval = RetrievalEngine(store)

    # Local only memory
    m_local = store.propose(
        subject="home_address",
        value="123 Maple Street",
        data_class=DataClass.LOCAL_ONLY,
    )
    store.approve(m_local.id)

    # Redactable memory
    m_redact = store.propose(
        subject="contact_info",
        value="Email is user@example.com for bookings",
        data_class=DataClass.REDACTABLE,
    )
    store.approve(m_redact.id)

    # Cloud query with cloud routing enabled
    cloud_results = retrieval.retrieve(
        provider="cloud",
        cloud_routing_enabled=True,
        profile=ProfileKind.TWIN,
    )
    subjects = [r.subject for r in cloud_results]
    assert "home_address" not in subjects  # LOCAL_ONLY filtered out
    assert "contact_info" in subjects

    contact_rec = next(r for r in cloud_results if r.subject == "contact_info")
    assert "user@example.com" not in contact_rec.value
    assert "[REDACTED_EMAIL]" in contact_rec.value
