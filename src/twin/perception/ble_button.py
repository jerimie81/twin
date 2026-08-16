"""Simulated BLE button manager with pairing, anti-replay, and battery health checks."""

from __future__ import annotations

from typing import Optional

from .types import BLEButtonEvent, ButtonEventKind


class BLEButtonManager:
    """Manages BLE button pairing, ownership, sequence numbers, and anti-replay verification."""

    def __init__(self) -> None:
        self._paired_devices: dict[str, str] = {}  # device_id -> owner_id
        self._last_sequences: dict[str, int] = {}   # device_id -> last_sequence_number
        self._seen_nonces: set[str] = set()
        self._device_battery: dict[str, int] = {}  # device_id -> battery_percentage

    def pair_device(self, device_id: str, owner_id: str) -> None:
        """Pair a device to a specific owner."""
        self._paired_devices[device_id] = owner_id
        self._last_sequences[device_id] = -1
        self._device_battery[device_id] = 100

    def unpair_device(self, device_id: str) -> None:
        """Unpair a device."""
        self._paired_devices.pop(device_id, None)
        self._last_sequences.pop(device_id, None)
        self._device_battery.pop(device_id, None)

    def is_paired(self, device_id: str) -> bool:
        return device_id in self._paired_devices

    def process_event(self, event: BLEButtonEvent) -> tuple[bool, str]:
        """Validate and process incoming BLE button event.
        
        Enforces:
        1. Device must be paired to the expected owner.
        2. Sequence number must strictly increase (anti-replay).
        3. Nonce must not have been previously observed (anti-replay).
        4. Battery level is tracked; low battery warning emitted.
        """
        # 1. Pairing check
        if event.device_id not in self._paired_devices:
            return False, f"Event rejected: device '{event.device_id}' is not paired."

        expected_owner = self._paired_devices[event.device_id]
        if event.owner_id != expected_owner:
            return False, f"Event rejected: device ownership mismatch (expected '{expected_owner}', got '{event.owner_id}')."

        # 2. Sequence number strictly increasing
        last_seq = self._last_sequences.get(event.device_id, -1)
        if event.sequence_number <= last_seq:
            return False, f"Event rejected: replay detected (seq {event.sequence_number} <= last {last_seq})."

        # 3. Nonce check
        if event.nonce in self._seen_nonces:
            return False, f"Event rejected: duplicate nonce '{event.nonce}'."

        self._last_sequences[event.device_id] = event.sequence_number
        self._seen_nonces.add(event.nonce)
        self._device_battery[event.device_id] = event.battery_percentage

        # 4. Battery / Event status
        if event.battery_percentage < 15 or event.event_kind == ButtonEventKind.BATTERY_LOW:
            return True, f"Button event '{event.event_kind.value}' accepted (WARNING: battery critically low: {event.battery_percentage}%)."

        return True, f"Button event '{event.event_kind.value}' accepted (seq={event.sequence_number})."
