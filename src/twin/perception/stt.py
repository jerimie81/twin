"""Speech-to-text (STT) adapter interfaces and deterministic mock implementations."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any, Optional

from pydantic import BaseModel, ConfigDict, Field


class STTResult(BaseModel):
    """Result of speech transcription."""
    model_config = ConfigDict(extra="forbid")

    text: str
    confidence: float = Field(default=1.0, ge=0.0, le=1.0)
    language: str = "en"
    duration_ms: int = 0
    words_count: int = 0
    metadata: dict[str, Any] = Field(default_factory=dict)


class BaseSTT(ABC):
    """Abstract STT adapter."""

    @abstractmethod
    def transcribe(self, audio_data: bytes | str, language: str = "en") -> STTResult:
        """Transcribe speech audio into text."""
        raise NotImplementedError


class MockSTT(BaseSTT):
    """Deterministic offline STT for testing and local simulation."""

    def __init__(self, default_language: str = "en") -> None:
        self.default_language = default_language
        self.transcription_override: Optional[str] = None

    def set_next_transcription(self, text: str) -> None:
        self.transcription_override = text

    def transcribe(self, audio_data: bytes | str, language: str = "en") -> STTResult:
        if self.transcription_override is not None:
            text = self.transcription_override
            self.transcription_override = None
        elif isinstance(audio_data, str):
            text = audio_data.strip()
        else:
            text = f"[mock-transcript] audio {len(audio_data)} bytes"

        words = len(text.split())
        return STTResult(
            text=text,
            confidence=0.98,
            language=language or self.default_language,
            duration_ms=max(100, words * 300),
            words_count=words,
            metadata={"adapter": "mock", "offline": True},
        )
