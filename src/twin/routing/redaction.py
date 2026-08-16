"""Redaction utilities for masking sensitive entities before cloud routing."""

from __future__ import annotations

import re

_EMAIL_PATTERN = re.compile(r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+")
_PHONE_PATTERN = re.compile(r"(\+?\d{1,3}[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}")
_BEARER_PATTERN = re.compile(r"(?i)(bearer\s+[a-zA-Z0-9_\-\.]{16,})|(api[_-]?key\s*[:=]\s*['\"]?[a-zA-Z0-9_\-]{16,}['\"]?)")
_SSN_PATTERN = re.compile(r"\b\d{3}-\d{2}-\d{4}\b")


def redact_sensitive_text(text: str) -> str:
    """Redact common sensitive entities and credentials from text before cloud routing."""
    redacted = _BEARER_PATTERN.sub("[REDACTED_SECRET]", text)
    redacted = _SSN_PATTERN.sub("[REDACTED_IDENTIFIER]", redacted)
    redacted = _EMAIL_PATTERN.sub("[REDACTED_EMAIL]", redacted)
    redacted = _PHONE_PATTERN.sub("[REDACTED_PHONE]", redacted)
    return redacted
