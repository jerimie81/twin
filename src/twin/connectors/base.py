"""Base connector abstractions for sandboxed simulated integrations.

All Phase 2 connectors are test-only, deterministic simulations. They enforce
credential validation, connector allowlists, test-only account boundaries,
idempotency, and audit receipts without contacting real external services.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Any, Optional

from pydantic import BaseModel, ConfigDict, Field


class CredentialStatus(str, Enum):
    ACTIVE = "active"
    REVOKED = "revoked"
    EXPIRED = "expired"
    MISSING = "missing"


class ConnectorKind(str, Enum):
    EMAIL = "email"
    CALENDAR = "calendar"
    MESSAGE = "message"


class ExecutionStatus(str, Enum):
    SUCCESS = "success"
    FAILED = "failed"
    DENIED = "denied"
    DUPLICATE = "duplicate"
    COMPENSATED = "compensated"


class ConnectorReceipt(BaseModel):
    """Immutable proof of a simulated connector execution."""
    model_config = ConfigDict(extra="forbid")

    receipt_id: str
    connector_id: str
    action_kind: str
    idempotency_key: str
    status: ExecutionStatus
    recipient: Optional[str] = None
    executed_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    details: dict[str, Any] = Field(default_factory=dict)
    retry_count: int = 0


class CompensationRecord(BaseModel):
    """Record of a compensating action taken after a partial or failed execution."""
    model_config = ConfigDict(extra="forbid")

    compensation_id: str
    original_receipt_id: str
    reason: str
    compensated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    status: str = "completed"


class ConnectorError(Exception):
    """Structured error from a connector."""
    def __init__(self, message: str, retryable: bool = False, status: CredentialStatus = CredentialStatus.ACTIVE) -> None:
        super().__init__(message)
        self.message = message
        self.retryable = retryable
        self.credential_status = status


class BaseConnector(ABC):
    """Abstract sandboxed connector interface."""

    def __init__(
        self,
        connector_id: str,
        kind: ConnectorKind,
        allowlist: Optional[list[str]] = None,
        test_accounts_only: bool = True,
    ) -> None:
        self.connector_id = connector_id
        self.kind = kind
        self.allowlist = set(allowlist or ["*@example.com", "+1555*", "test-*"])
        self.test_accounts_only = test_accounts_only
        self.credential_status = CredentialStatus.ACTIVE
        self._execution_history: dict[str, ConnectorReceipt] = {}  # idempotency_key -> receipt

    def is_allowed_target(self, target: str) -> bool:
        """Check if target matches the allowlist and test account restriction."""
        if not target:
            return False
        if self.test_accounts_only:
            # Prohibit real non-test patterns
            if not (
                target.endswith("@example.com")
                or target.endswith("@test.local")
                or target.startswith("+1555")
                or target.startswith("test-")
                or "sandbox" in target.lower()
            ):
                return False

        if "*" in self.allowlist or target in self.allowlist:
            return True

        for pattern in self.allowlist:
            if pattern.startswith("*@") and target.endswith(pattern[1:]):
                return True
            if pattern.endswith("*") and target.startswith(pattern[:-1]):
                return True

        return False

    def revoke_credentials(self) -> None:
        """Revoke connector credentials for testing revoked-credential fail-closed behavior."""
        self.credential_status = CredentialStatus.REVOKED

    def restore_credentials(self) -> None:
        """Restore active credentials."""
        self.credential_status = CredentialStatus.ACTIVE

    @abstractmethod
    def execute(self, payload: dict[str, Any], idempotency_key: str) -> ConnectorReceipt:
        """Execute the simulated action idempotently."""
        raise NotImplementedError
