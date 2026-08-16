"""Hybrid provider: local preprocessing + approved cloud reasoning.

For Phase 1 the hybrid adapter is a stub that fails closed. Its purpose is to
hold the interface shape so routing/policy code can reason about it.
"""

from __future__ import annotations

from typing import Any

from .base import (
    FailureKind,
    Provider,
    ProviderCapabilities,
    ProviderFailure,
)


class HybridProvider(Provider):
    """Hybrid provider adapter. Fails closed until explicitly configured."""

    def __init__(
        self,
        *,
        local_endpoint: str | None = None,
        cloud_endpoint: str | None = None,
        cloud_api_key: str | None = None,
        model: str = "hybrid-default",
    ) -> None:
        self._local_endpoint = local_endpoint
        self._cloud_endpoint = cloud_endpoint
        self._has_cloud_key = bool(cloud_api_key)
        self._model = model
        self._capabilities = ProviderCapabilities(
            name="hybrid",
            model=model,
            streaming=True,
            tool_use=True,
            max_context_tokens=0,
        )

    def generate(self, prompt: str, **kwargs: Any) -> dict[str, Any]:
        if not (self._local_endpoint and self._cloud_endpoint and self._has_cloud_key):
            raise ProviderFailure(
                kind=FailureKind.NOT_CONFIGURED,
                message="Hybrid provider is not configured.",
                retryable=False,
            )
        raise ProviderFailure(
            kind=FailureKind.NOT_CONFIGURED,
            message="Hybrid provider adapter is not yet implemented in Phase 1.",
            retryable=False,
        )

    @property
    def name(self) -> str:
        return "hybrid"

    @property
    def capabilities(self) -> ProviderCapabilities:
        return self._capabilities
