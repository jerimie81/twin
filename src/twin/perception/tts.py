"""Text-to-speech (TTS) adapter interfaces and deterministic mock implementations."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any, Optional

from pydantic import BaseModel, ConfigDict, Field


class TTSResult(BaseModel):
    """Result of audio synthesis."""
    model_config = ConfigDict(extra="forbid")

    audio_bytes: bytes
    format: str = "wav"
    duration_ms: int = 0
    voice_id: str = "standard-synthetic"
    is_voice_clone: bool = False
    metadata: dict[str, Any] = Field(default_factory=dict)


class BaseTTS(ABC):
    """Abstract TTS adapter."""

    @abstractmethod
    def synthesize(
        self,
        text: str,
        voice_id: str = "standard-synthetic",
        speed: float = 1.0,
        allow_clone: bool = False,
    ) -> TTSResult:
        """Synthesize text into speech audio."""
        raise NotImplementedError


class MockTTS(BaseTTS):
    """Deterministic offline TTS implementation."""

    def __init__(self, default_voice_id: str = "standard-synthetic") -> None:
        self.default_voice_id = default_voice_id

    def synthesize(
        self,
        text: str,
        voice_id: Optional[str] = None,
        speed: float = 1.0,
        allow_clone: bool = False,
    ) -> TTSResult:
        vid = voice_id or self.default_voice_id
        is_clone = vid.startswith("user-clone-")

        if is_clone and not allow_clone:
            # Enforce safety rule: voice clone is prohibited unless explicitly authorized
            raise ValueError(f"Voice clone '{vid}' requires explicit consent and authorization policy.")

        # Deterministic dummy WAV header + text payload
        fake_wav = b"RIFF" + b"\x00" * 36 + text.encode("utf-8")
        words = len(text.split())
        duration_ms = int(max(100, words * 350) / max(0.5, speed))

        return TTSResult(
            audio_bytes=fake_wav,
            format="wav",
            duration_ms=duration_ms,
            voice_id=vid,
            is_voice_clone=is_clone,
            metadata={"adapter": "mock", "offline": True, "chars": len(text)},
        )
