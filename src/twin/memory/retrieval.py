"""Retrieval engine with profile isolation, sensitivity gating, and cloud redaction."""

from __future__ import annotations

from typing import Iterable, Optional

from ..profiles.types import ProfileKind
from ..routing.redaction import redact_sensitive_text
from .store import MemoryStore
from .types import DataClass, MemoryRecord, ProfileScope, Sensitivity

_SENSITIVITY_LEVELS = {
    Sensitivity.PUBLIC: 1,
    Sensitivity.INTERNAL: 2,
    Sensitivity.SENSITIVE: 3,
    Sensitivity.RESTRICTED: 4,
}


def can_profile_access_scope(profile: ProfileKind, scope: ProfileScope) -> bool:
    """Strict profile isolation boundary.
    
    - TWIN profile: can access TWIN and SHARED memories.
    - ASSISTANT profile: can access ASSISTANT and SHARED memories.
    - ASSISTANT profile can NEVER access TWIN private memories.
    """
    if profile == ProfileKind.TWIN:
        return scope in (ProfileScope.TWIN, ProfileScope.SHARED)
    if profile == ProfileKind.ASSISTANT:
        return scope in (ProfileScope.ASSISTANT, ProfileScope.SHARED)
    return False


class RetrievalEngine:
    """Evaluates queries against MemoryStore while enforcing safety and isolation invariants."""

    def __init__(self, store: MemoryStore) -> None:
        self._store = store

    def retrieve(
        self,
        query: str = "",
        *,
        profile: ProfileKind = ProfileKind.TWIN,
        consent_scope: str = "owner",
        max_sensitivity: Sensitivity = Sensitivity.INTERNAL,
        provider: str = "mock",
        cloud_routing_enabled: bool = False,
    ) -> list[MemoryRecord]:
        """Retrieve visible memories matching criteria, enforcing boundaries."""
        all_records = self._store.list_all(include_deleted=True)
        max_sens_level = _SENSITIVITY_LEVELS.get(max_sensitivity, 2)
        is_cloud = provider.lower() in ("cloud", "hybrid")

        results: list[MemoryRecord] = []
        query_tokens = [t.lower() for t in query.split() if t.strip()]

        for record in all_records:
            # 1. Lifecycle visibility check (filters out deleted, proposed, rejected, expired)
            if not record.is_visible():
                continue

            # 2. Profile isolation check
            if not can_profile_access_scope(profile, record.profile_scope):
                continue

            # 3. Consent scope check
            if record.consent_scope != consent_scope and consent_scope != "*":
                continue

            # 4. Sensitivity gating
            record_sens_level = _SENSITIVITY_LEVELS.get(record.sensitivity, 2)
            if record_sens_level > max_sens_level:
                continue

            # 5. Cloud provider gating
            if is_cloud:
                if not cloud_routing_enabled or record.data_class == DataClass.LOCAL_ONLY:
                    continue

            # 6. Text relevance matching (if query supplied)
            if query_tokens:
                searchable_text = f"{record.subject} {record.value} {record.context} {' '.join(record.tags)}".lower()
                if not any(token in searchable_text for token in query_tokens):
                    continue

            # 7. Redaction for cloud-routed REDACTABLE items
            if is_cloud and record.data_class == DataClass.REDACTABLE:
                redacted_value = redact_sensitive_text(record.value)
                record_copy = record.model_copy(update={"value": redacted_value})
                results.append(record_copy)
            else:
                results.append(record)

        return results
