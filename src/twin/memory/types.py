"""Memory domain types for Twin.

This module defines the durable memory record and its lifecycle. Memory is
proposed first and approved only through the Daily Review flow. Records carry
provenance, sensitivity, consent scope, and routing classification so the
policy engine can reason about retrieval and external send.
"""

from __future__ import annotations

from datetime import datetime, timezone
from enum import Enum
from typing import Any, Optional

from pydantic import BaseModel, ConfigDict, Field


class MemoryStatus(str, Enum):
    PROPOSED = "proposed"
    APPROVED = "approved"
    CORRECTED = "corrected"
    REJECTED = "rejected"
    EXPIRED = "expired"
    EXPORTED = "exported"
    DELETED = "deleted"


class ObservedOrInferred(str, Enum):
    OBSERVED = "observed"
    INFERRED = "inferred"
    USER_STATED = "user_stated"


class Sensitivity(str, Enum):
    PUBLIC = "public"
    INTERNAL = "internal"
    SENSITIVE = "sensitive"
    RESTRICTED = "restricted"


class DataClass(str, Enum):
    LOCAL_ONLY = "local_only"
    REDACTABLE = "redactable"
    CLOUD_ALLOWED = "cloud_allowed"


class ProfileScope(str, Enum):
    TWIN = "twin"
    ASSISTANT = "assistant"
    SHARED = "shared"


class CorrectionEntry(BaseModel):
    """A single user-visible correction on a memory record."""
    model_config = ConfigDict(extra="forbid")

    timestamp: datetime
    previous_value: str
    new_value: str
    note: Optional[str] = None
    actor: str = "owner"


class MemoryRecord(BaseModel):
    """A durable memory item. Always proposed first; durable only after approval.

    Required fields come from PROJECT_PROGRESS.md:
    id, subject, value, context, source_type, source_ref,
    observed_or_inferred, profile_scope, sensitivity, consent_scope,
    confidence, created_at, expires_at, status, correction_history,
    model_version, deletion_tombstone.
    """

    model_config = ConfigDict(extra="forbid")

    id: str
    subject: str
    value: str
    context: str = ""
    source_type: str = "user_statement"
    source_ref: str = ""

    observed_or_inferred: ObservedOrInferred = ObservedOrInferred.USER_STATED
    profile_scope: ProfileScope = ProfileScope.TWIN
    sensitivity: Sensitivity = Sensitivity.INTERNAL
    consent_scope: str = "owner"

    data_class: DataClass = DataClass.LOCAL_ONLY

    confidence: float = Field(default=1.0, ge=0.0, le=1.0)
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    expires_at: Optional[datetime] = None
    status: MemoryStatus = MemoryStatus.PROPOSED

    correction_history: list[CorrectionEntry] = Field(default_factory=list)
    model_version: str = "twin-0.1.0"
    deletion_tombstone: Optional[datetime] = None

    tags: list[str] = Field(default_factory=list)

    def is_terminal(self) -> bool:
        """Records in a terminal state cannot transition further (except export)."""
        return self.status in {
            MemoryStatus.REJECTED,
            MemoryStatus.EXPIRED,
            MemoryStatus.DELETED,
        }

    def is_visible(self) -> bool:
        """Records that should be returned by retrieval filters."""
        if self.deletion_tombstone is not None:
            return False
        if self.status in {
            MemoryStatus.PROPOSED,
            MemoryStatus.REJECTED,
            MemoryStatus.EXPIRED,
            MemoryStatus.DELETED,
        }:
            return False
        if self.expires_at is not None and datetime.now(timezone.utc) >= self.expires_at:
            return False
        return True


class MemoryExport(BaseModel):
    """A serializable export bundle for a memory record."""
    model_config = ConfigDict(extra="forbid")

    exported_at: datetime
    record: MemoryRecord
    schema_version: str = "0.1.0"


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


def _unused_silence_linters(_: Any) -> None:
    """Suppress unused-import warnings in downstream modules."""
    return None
