"""Domain types for sandboxed Assistant drafting workflows."""

from __future__ import annotations

from datetime import datetime, timezone
from enum import Enum
from typing import Any, Optional

from pydantic import BaseModel, ConfigDict, Field

from ..connectors.base import ConnectorReceipt


class DraftKind(str, Enum):
    EMAIL = "email"
    CALENDAR = "calendar"
    MESSAGE = "message"


class DraftStatus(str, Enum):
    DRAFTED = "drafted"
    PREVIEWED = "previewed"
    APPROVED = "approved"
    REJECTED = "rejected"
    EXECUTED = "executed"
    FAILED = "failed"
    COMPENSATED = "compensated"


class DisclosurePolicy(str, Enum):
    MANDATORY = "mandatory"
    CUSTOM = "custom"
    PROHIBIT_UNDISCLOSED = "prohibit_undisclosed"


class ResolutionContext(BaseModel):
    """Contextual metadata resolved before drafting."""
    model_config = ConfigDict(extra="forbid")

    raw_recipient: Optional[str] = None
    resolved_recipient: Optional[str] = None
    raw_date: Optional[str] = None
    resolved_iso_date: Optional[str] = None
    timezone: str = "UTC"
    raw_attachments: list[str] = Field(default_factory=list)
    resolved_attachments: list[str] = Field(default_factory=list)
    quoted_context: Optional[str] = None


class DraftItem(BaseModel):
    """An Assistant draft item with explicit lifecycle and human-in-the-loop approvals."""
    model_config = ConfigDict(extra="forbid")

    id: str
    kind: DraftKind
    recipient: str
    subject: Optional[str] = None
    body: str
    disclosure_banner: str
    attachments: list[str] = Field(default_factory=list)
    context: ResolutionContext = Field(default_factory=ResolutionContext)
    status: DraftStatus = DraftStatus.DRAFTED
    approval_token: Optional[str] = None
    idempotency_key: str
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    executed_at: Optional[datetime] = None
    receipt: Optional[ConnectorReceipt] = None
    error_message: Optional[str] = None

    def full_payload(self) -> str:
        """The complete disclosed message that would be transmitted."""
        parts = []
        if self.disclosure_banner:
            parts.append(self.disclosure_banner)
        if self.context.quoted_context:
            parts.append(f"> {self.context.quoted_context.strip()}\n")
        parts.append(self.body)
        return "\n\n".join(parts)
