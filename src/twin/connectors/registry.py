"""Connector registry and lookup."""

from __future__ import annotations

from typing import Optional

from .base import BaseConnector, ConnectorKind
from .calendar import FakeCalendarConnector
from .email import FakeEmailConnector
from .message import FakeMessageConnector


class ConnectorRegistry:
    """Registry managing available sandboxed connectors."""

    def __init__(self) -> None:
        self._connectors: dict[str, BaseConnector] = {}
        # Pre-register default fake connectors
        self.register(FakeEmailConnector())
        self.register(FakeCalendarConnector())
        self.register(FakeMessageConnector())

    def register(self, connector: BaseConnector) -> None:
        self._connectors[connector.connector_id] = connector
        # Also index by kind if unique
        self._connectors[f"default-{connector.kind.value}"] = connector

    def get(self, connector_id: str) -> Optional[BaseConnector]:
        return self._connectors.get(connector_id)

    def get_by_kind(self, kind: ConnectorKind) -> Optional[BaseConnector]:
        return self._connectors.get(f"default-{kind.value}")

    def list_all(self) -> list[BaseConnector]:
        seen = set()
        result = []
        for conn in self._connectors.values():
            if conn.connector_id not in seen:
                seen.add(conn.connector_id)
                result.append(conn)
        return result
