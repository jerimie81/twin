from twin.audit.log import AuditLog
from twin.audit.types import AuditEventType
from twin.memory.store import MemoryStore
from twin.memory.types import MemoryStatus, ObservedOrInferred
from twin.review.session import DailyReviewSession


def test_daily_review_workflow():
    store = MemoryStore()
    audit = AuditLog()
    review = DailyReviewSession(store, audit)

    # 1. Propose memory
    m1 = store.propose(
        subject="favorite_tea",
        value="Earl Grey with lemon",
        source_type="chat",
        source_ref="turn_42",
        observed_or_inferred=ObservedOrInferred.INFERRED,
        confidence=0.85,
    )
    m2 = store.propose(
        subject="commute",
        value="Takes subway line 2",
    )

    pending = review.list_pending()
    assert len(pending) == 2

    # 2. Explain m1
    exp = review.explain(m1.id)
    assert exp["subject"] == "favorite_tea"
    assert "85%" in exp["explanation"]

    # 3. Edit & accept m1
    m1_edited = review.edit(m1.id, new_value="Earl Grey with honey")
    assert m1_edited.value == "Earl Grey with honey"
    m1_accepted = review.accept(m1.id)
    assert m1_accepted.status == MemoryStatus.APPROVED

    # 4. Reject m2
    m2_rejected = review.reject(m2.id, reason="Incorrect inference")
    assert m2_rejected.status == MemoryStatus.REJECTED

    # 5. Export
    exports = review.export_all()
    assert len(exports) == 2  # m1 and m2 (both non-deleted)

    # 6. Audit trail verified
    assert len(audit.events) == 3
    event_types = [e.event_type for e in audit.events]
    assert AuditEventType.MEMORY_CORRECTED in event_types
    assert AuditEventType.MEMORY_APPROVED in event_types
    assert AuditEventType.MEMORY_REJECTED in event_types
    ok, _ = audit.verify()
    assert ok is True
