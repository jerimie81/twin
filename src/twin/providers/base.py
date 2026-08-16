"""Provider interface contract.

The provider interface is the seam between Twin and any inference backend.
Every adapter (mock, local, cloud, hybrid) implements this interface and
exposes its capabilities so the policy engine can reason about routing.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Iterator, Optional


class FailureKind(str, Enum):
    NONE = "none"
    NOT_CONFIGURED = "not_configured"
    NETWORK = "network"
    TIMEOUT = "timeout"
    AUTH = "auth"
    RATE_LIMIT = "rate_limit"
    CONTENT_FILTER = "content_filter"
    INTERNAL = "internal"


@dataclass
class ProviderCapabilities:
    """Static capability advertisement for a provider."""
    name: str
    model: str
    model_version: str = ""
    streaming: bool = False
    tool_use: bool = False
    max_context_tokens: int = 0
    cost_per_1k_input_usd: float = 0.0
    cost_per_1k_output_usd: float = 0.0
    extra: dict[str, Any] = field(default_factory=dict)


@dataclass
class ProviderFailure(Exception):
    """A structured failure from a provider."""
    kind: FailureKind
    message: str
    retryable: bool = False

    def __str__(self) -> str:  # pragma: no cover - trivial
        return f"{self.kind.value}: {self.message}"


@dataclass
class ProviderResponse:
    """A successful provider response."""
    content: str
    provider: str
    model: str
    latency_ms: int = 0
    metadata: dict[str, Any] = field(default_factory=dict)


class Provider(ABC):
    """Abstract base class for all inference providers.

    Adapters must implement both ``generate`` and ``capabilities``.
    """

    @abstractmethod
    def generate(self, prompt: str, **kwargs: Any) -> dict[str, Any]:
        """Generate a response. Must raise ProviderFailure on error.

        Returns a dict for backward compatibility with the legacy interface
        while new code should rely on ``ProviderResponse``.
        """
        raise NotImplementedError

    def stream(self, prompt: str, **kwargs: Any) -> Iterator[str]:
        """Optional streaming API. Default falls back to ``generate``."""
        response = self.generate(prompt, **kwargs)
        content = response.get("content", "") if isinstance(response, dict) else ""
        yield content

    @property
    @abstractmethod
    def name(self) -> str:
        """Name of the provider interface (e.g. 'mock', 'local')."""
        raise NotImplementedError

    @property
    def capabilities(self) -> ProviderCapabilities:
        """Static capability metadata. Default is conservative."""
        return ProviderCapabilities(name=self.name, model="unknown")
