"""Sensor stream buffer, retention expiry, and deletion verification."""

from __future__ import annotations

import uuid
from datetime import datetime, timedelta, timezone
from typing import Any, Optional

from pydantic import BaseModel, ConfigDict, Field


class BufferedSensorItem(BaseModel):
    """Minimally buffered sensor snippet."""
    model_config = ConfigDict(extra="forbid")

    item_id: str
    sensor_type: str
    feature_summary: str
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    expires_at: datetime
    raw_payload_cleared: bool = True
    deleted: bool = False


class SensorRetentionManager:
    """Manages sensor data minimization, retention TTL expiry, and deletion verification."""

    def __init__(self, default_ttl_hours: int = 24) -> None:
        self.default_ttl = timedelta(hours=default_ttl_hours)
        self._buffer: dict[str, BufferedSensorItem] = {}

    def buffer_item(
        self,
        sensor_type: str,
        feature_summary: str,
        ttl: Optional[timedelta] = None,
    ) -> BufferedSensorItem:
        """Store a minimized sensor event snippet."""
        now = datetime.now(timezone.utc)
        item_id = f"buf_{uuid.uuid4().hex[:12]}"
        item = BufferedSensorItem(
            item_id=item_id,
            sensor_type=sensor_type,
            feature_summary=feature_summary,
            created_at=now,
            expires_at=now + (ttl or self.default_ttl),
            raw_payload_cleared=True,
            deleted=False,
        )
        self._buffer[item_id] = item
        return item

    def purge_expired(self, current_time: Optional[datetime] = None) -> int:
        """Purge items exceeding their retention expiry timestamp."""
        now = current_time or datetime.now(timezone.utc)
        expired_ids = [
            item_id for item_id, item in self._buffer.items()
            if item.expires_at <= now or item.deleted
        ]
        for item_id in expired_ids:
            del self._buffer[item_id]
        return len(expired_ids)

    def delete_item(self, item_id: str) -> bool:
        """Explicitly delete a buffered item."""
        if item_id in self._buffer:
            del self._buffer[item_id]
            return True
        return False

    def verify_deletion(self, item_id: str) -> bool:
        """Verification check: returns True if item is completely absent from buffer."""
        return item_id not in self._buffer

    def count_active(self) -> int:
        return len(self._buffer)
