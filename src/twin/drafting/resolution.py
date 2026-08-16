"""Resolution engine for recipients, dates, timezones, attachments, and quotes."""

from __future__ import annotations

import os
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

from .types import ResolutionContext

ALLOWED_ATTACHMENT_EXTENSIONS = {".pdf", ".txt", ".csv", ".json", ".png", ".jpg", ".jpeg", ".md"}
MAX_ATTACHMENT_BYTES = 10 * 1024 * 1024  # 10 MB limit


class ResolutionError(Exception):
    """Raised when resolution fails or validation fails."""
    pass


class ResolutionEngine:
    """Resolves raw inputs into sanitized, canonical entities."""

    def __init__(self, contact_book: Optional[dict[str, str]] = None) -> None:
        self.contact_book = contact_book or {
            "alice": "alice@example.com",
            "bob": "bob@example.com",
            "carol": "+15551234567",
            "support": "support@test.local",
        }

    def resolve_recipient(self, raw_recipient: str) -> str:
        """Resolve a contact name, alias, or validate email/phone."""
        cleaned = raw_recipient.strip()
        if not cleaned:
            raise ResolutionError("Recipient cannot be empty.")

        # Check contact book alias
        lower_key = cleaned.lower()
        if lower_key in self.contact_book:
            return self.contact_book[lower_key]

        # Validate standard patterns
        if "@" in cleaned:
            # Basic email sanity
            if not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", cleaned):
                raise ResolutionError(f"Invalid email recipient format: {raw_recipient}")
            return cleaned

        if cleaned.startswith("+") or cleaned.isdigit() or cleaned.startswith("test-"):
            return cleaned

        raise ResolutionError(f"Unable to resolve recipient alias: {raw_recipient}")

    def resolve_date_and_timezone(
        self,
        raw_date: Optional[str],
        tz_name: str = "UTC",
    ) -> tuple[Optional[str], str]:
        """Resolve raw date into ISO-8601 string and validate timezone."""
        if not raw_date:
            return None, tz_name

        cleaned = raw_date.strip()
        # Check ISO format
        try:
            dt = datetime.fromisoformat(cleaned)
            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=timezone.utc)
            return dt.isoformat(), tz_name
        except ValueError:
            pass

        # Handle simple keywords like 'now', 'today'
        if cleaned.lower() in ("now", "today"):
            return datetime.now(timezone.utc).isoformat(), tz_name

        raise ResolutionError(f"Unable to resolve date format: '{raw_date}'. Expected ISO format.")

    def resolve_attachments(self, attachments: list[str]) -> list[str]:
        """Validate attachment file extensions and sizes."""
        resolved = []
        for path_str in attachments:
            p = Path(path_str)
            ext = p.suffix.lower()
            if ext not in ALLOWED_ATTACHMENT_EXTENSIONS:
                raise ResolutionError(
                    f"Attachment '{path_str}' has unsupported extension '{ext}'. Allowed: {sorted(ALLOWED_ATTACHMENT_EXTENSIONS)}"
                )
            if p.is_file():
                size = p.stat().st_size
                if size > MAX_ATTACHMENT_BYTES:
                    raise ResolutionError(f"Attachment '{path_str}' exceeds 10MB limit ({size} bytes).")
            resolved.append(str(p))
        return resolved

    def format_quote(self, quoted_text: Optional[str]) -> Optional[str]:
        """Format quoted context with standard email/message indentation."""
        if not quoted_text:
            return None
        lines = quoted_text.strip().split("\n")
        return "\n".join(f"> {line}" for line in lines)

    def resolve_all(
        self,
        raw_recipient: str,
        raw_date: Optional[str] = None,
        tz_name: str = "UTC",
        raw_attachments: Optional[list[str]] = None,
        quoted_text: Optional[str] = None,
    ) -> ResolutionContext:
        """Run all resolution steps and bundle into a ResolutionContext."""
        res_recipient = self.resolve_recipient(raw_recipient)
        res_date, res_tz = self.resolve_date_and_timezone(raw_date, tz_name)
        res_attach = self.resolve_attachments(raw_attachments or [])
        res_quote = self.format_quote(quoted_text)

        return ResolutionContext(
            raw_recipient=raw_recipient,
            resolved_recipient=res_recipient,
            raw_date=raw_date,
            resolved_iso_date=res_date,
            timezone=res_tz,
            raw_attachments=raw_attachments or [],
            resolved_attachments=res_attach,
            quoted_context=res_quote,
        )
