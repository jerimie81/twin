"""Encrypted snapshot export and import for secure device migration and backup."""

from __future__ import annotations

import base64
import hashlib
import hmac
import json
import os
from typing import Any

from pydantic import BaseModel, ConfigDict

from twin.audit.types import AuditEvent
from twin.memory.types import MemoryRecord


class SnapshotPackage(BaseModel):
    """Plaintext bundle before authenticated envelope encapsulation."""
    model_config = ConfigDict(extra="forbid")

    version: str = "1.0.0"
    created_at_utc: str
    memories: list[dict[str, Any]]
    audit_events: list[dict[str, Any]]


class EncryptedSnapshotEnvelope(BaseModel):
    """Encrypted/authenticated envelope format for portability and zero-knowledge backup."""
    model_config = ConfigDict(extra="forbid")

    salt_b64: str
    iv_b64: str
    ciphertext_b64: str
    hmac_signature_b64: str


class SnapshotManager:
    """Handles snapshot packaging, key derivation, and authenticated encryption/decryption."""

    @classmethod
    def _derive_keys(cls, passphrase: str, salt: bytes) -> tuple[bytes, bytes]:
        """Derive 32-byte encryption key and 32-byte auth key via PBKDF2."""
        master = hashlib.pbkdf2_hmac("sha256", passphrase.encode("utf-8"), salt, iterations=100_000, dklen=64)
        return master[:32], master[32:]

    @classmethod
    def _xor_cipher(cls, data: bytes, key: bytes, iv: bytes) -> bytes:
        """Stream keystream synthesis via repeated HMAC-SHA256 blocks."""
        out = bytearray(len(data))
        block_idx = 0
        offset = 0
        while offset < len(data):
            block_key = hmac.new(key, iv + block_idx.to_bytes(4, "big"), hashlib.sha256).digest()
            chunk_len = min(32, len(data) - offset)
            for i in range(chunk_len):
                out[offset + i] = data[offset + i] ^ block_key[i]
            offset += chunk_len
            block_idx += 1
        return bytes(out)

    @classmethod
    def export_encrypted_snapshot(
        cls,
        memories: list[MemoryRecord],
        audit_events: list[AuditEvent],
        passphrase: str,
    ) -> EncryptedSnapshotEnvelope:
        """Export memories and audit events to an authenticated encrypted snapshot."""
        payload = SnapshotPackage(
            created_at_utc="2026-08-16T00:00:00Z",
            memories=[m.model_dump() for m in memories],
            audit_events=[e.model_dump() for e in audit_events],
        )
        plaintext = payload.model_dump_json().encode("utf-8")

        salt = os.urandom(16)
        iv = os.urandom(16)
        enc_key, auth_key = cls._derive_keys(passphrase, salt)

        ciphertext = cls._xor_cipher(plaintext, enc_key, iv)
        sig = hmac.new(auth_key, salt + iv + ciphertext, hashlib.sha256).digest()

        return EncryptedSnapshotEnvelope(
            salt_b64=base64.b64encode(salt).decode("ascii"),
            iv_b64=base64.b64encode(iv).decode("ascii"),
            ciphertext_b64=base64.b64encode(ciphertext).decode("ascii"),
            hmac_signature_b64=base64.b64encode(sig).decode("ascii"),
        )

    @classmethod
    def import_encrypted_snapshot(
        cls,
        envelope: EncryptedSnapshotEnvelope,
        passphrase: str,
    ) -> tuple[list[MemoryRecord], list[AuditEvent]]:
        """Decrypt and verify an encrypted snapshot envelope."""
        salt = base64.b64decode(envelope.salt_b64)
        iv = base64.b64decode(envelope.iv_b64)
        ciphertext = base64.b64decode(envelope.ciphertext_b64)
        expected_sig = base64.b64decode(envelope.hmac_signature_b64)

        enc_key, auth_key = cls._derive_keys(passphrase, salt)
        computed_sig = hmac.new(auth_key, salt + iv + ciphertext, hashlib.sha256).digest()

        if not hmac.compare_digest(computed_sig, expected_sig):
            raise ValueError("AUTHENTICATION FAILURE: Snapshot signature mismatch or wrong passphrase.")

        plaintext = cls._xor_cipher(ciphertext, enc_key, iv)
        package = SnapshotPackage.model_validate_json(plaintext.decode("utf-8"))

        memories = [MemoryRecord.model_validate(m) for m in package.memories]
        audit_events = [AuditEvent.model_validate(e) for e in package.audit_events]

        return memories, audit_events
