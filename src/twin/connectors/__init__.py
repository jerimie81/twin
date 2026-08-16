"""Connectors package: sandboxed simulated integrations."""

from .base import (
    BaseConnector,
    CompensationRecord,
    ConnectorError,
    ConnectorKind,
    ConnectorReceipt,
    CredentialStatus,
    ExecutionStatus,
)
from .calendar import FakeCalendarConnector
from .email import FakeEmailConnector
from .message import FakeMessageConnector
from .registry import ConnectorRegistry

__all__ = [
    "BaseConnector",
    "CompensationRecord",
    "ConnectorError",
    "ConnectorKind",
    "ConnectorReceipt",
    "ConnectorRegistry",
    "CredentialStatus",
    "ExecutionStatus",
    "FakeCalendarConnector",
    "FakeEmailConnector",
    "FakeMessageConnector",
]
