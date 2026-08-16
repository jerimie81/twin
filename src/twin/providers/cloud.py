"""Cloud provider adapter. Fails closed until explicitly configured.

Secrets live in configuration, never in memory. The adapter never holds
credentials as instance attributes that survive beyond the call boundary.
"""

from __future__ import annotations

from typing import Any

from .base import (
    FailureKind,
    Provider,
    ProviderCapabilities,
    ProviderFailure,
)


class CloudProvider(Provider):
    """Cloud provider adapter. Fails closed until explicitly configured."""

    def __init__(
        self,
        *,
        model: str = "cloud-default",
        api_key: str | None = None,
        endpoint: str | None = None,
    ) -> None:
        # The api_key is intentionally only kept in this scope. The caller is
        # responsible for sourcing it from environment / configuration and for
        # never persisting it.
        self._model = model
        self._endpoint = endpoint
        self._has_key = bool(api_key)
        self._capabilities = ProviderCapabilities(
            name="cloud",
            model=model,
            streaming=True,
            tool_use=True,
            max_context_tokens=0,
        )

    def generate(self, prompt: str, **kwargs: Any) -> dict[str, Any]:
        if not (self._has_key and self._endpoint):
            raise ProviderFailure(
                kind=FailureKind.NOT_CONFIGURED,
                message="Cloud provider is not configured.",
                retryable=False,
            )
        raise ProviderFailure(
            kind=FailureKind.NOT_CONFIGURED,
            message="Cloud provider adapter is not yet implemented in Phase 1.",
            retryable=False,
        )

    @property
    def name(self) -> str:
        return "cloud"

    @property
    def capabilities(self) -> ProviderCapabilities:
        return self._capabilities
