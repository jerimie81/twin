"""Deterministic offline MockProvider.

Used for tests and as a default. Generates no network traffic and never
fails except when explicitly constructed to do so (for failure-injection
tests).
"""

from __future__ import annotations

import re
from typing import Any

from .base import (
    FailureKind,
    Provider,
    ProviderCapabilities,
    ProviderFailure,
    ProviderResponse,
)


def _default_echo(content: str) -> str:
    """Deterministic, dependency-free response used by the mock provider.

    The mock does not invent facts. It echoes a brief summary of the input
    so downstream code can verify the contract end-to-end.
    """
    snippet = re.sub(r"\s+", " ", content).strip()
    if len(snippet) > 60:
        snippet = snippet[:57] + "..."
    return f"[mock] Received {len(content)} chars: {snippet}"


class MockProvider(Provider):
    """A deterministic offline provider for testing and validation.

    By default the provider never fails. ``fail_with`` can inject a single
    structured failure on the next call for failure-path tests.
    """

    def __init__(
        self,
        *,
        response_fn=None,
        fail_with: ProviderFailure | None = None,
        model: str = "mock-deterministic",
    ) -> None:
        self._response_fn = response_fn or _default_echo
        self._fail_with = fail_with
        self._capabilities = ProviderCapabilities(
            name="mock",
            model=model,
            model_version="0.1.0",
            streaming=True,
            tool_use=False,
            max_context_tokens=4096,
            cost_per_1k_input_usd=0.0,
            cost_per_1k_output_usd=0.0,
            extra={"offline": True},
        )

    def generate(self, prompt: str, **kwargs: Any) -> dict[str, Any]:
        if self._fail_with is not None:
            failure = self._fail_with
            self._fail_with = None  # one-shot
            raise failure
        response = self._response_fn(prompt, **kwargs)
        latency_ms = 1
        return {
            "status": "success",
            "content": response,
            "metadata": {
                "provider": self.name,
                "model": self._capabilities.model,
                "offline": True,
                "latency_ms": latency_ms,
            },
        }

    def as_response(self, prompt: str) -> ProviderResponse:
        """Helper returning a typed ProviderResponse instead of the legacy dict."""
        result = self.generate(prompt)
        return ProviderResponse(
            content=result["content"],
            provider=self.name,
            model=self._capabilities.model,
            latency_ms=result["metadata"].get("latency_ms", 0),
            metadata=result["metadata"],
        )

    def stream(self, prompt: str, **kwargs: Any):
        yield self.generate(prompt, **kwargs).get("content", "")

    @property
    def name(self) -> str:
        return "mock"

    @property
    def capabilities(self) -> ProviderCapabilities:
        return self._capabilities

    def inject_failure(self, failure: ProviderFailure) -> None:
        """Queue a one-shot failure for the next call."""
        self._fail_with = failure
