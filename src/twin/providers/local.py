"""Local provider adapter (Ollama / Llama.cpp REST compatibility)."""

from __future__ import annotations

import json
import urllib.error
import urllib.request
from typing import Any

from .base import (
    FailureKind,
    Provider,
    ProviderCapabilities,
    ProviderFailure,
)


class LocalProvider(Provider):
    """Local provider adapter for Ollama / Llama.cpp server endpoints."""

    def __init__(
        self,
        *,
        model: str = "llama3:8b",
        endpoint: str | None = None,
        timeout_seconds: float = 30.0,
    ) -> None:
        self._model = model
        self._endpoint = endpoint.rstrip("/") if endpoint else None
        self._timeout = timeout_seconds
        self._capabilities = ProviderCapabilities(
            name="local",
            model=model,
            streaming=True,
            tool_use=False,
            max_context_tokens=8192,
        )

    def generate(self, prompt: str, **kwargs: Any) -> dict[str, Any]:
        if not self._endpoint:
            raise ProviderFailure(
                kind=FailureKind.NOT_CONFIGURED,
                message="Local provider endpoint is not configured (e.g. http://127.0.0.1:11434).",
                retryable=False,
            )

        url = f"{self._endpoint}/api/generate"
        payload = {
            "model": self._model,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": kwargs.get("temperature", 0.7),
            },
        }

        req = urllib.request.Request(
            url,
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )

        try:
            with urllib.request.urlopen(req, timeout=self._timeout) as resp:
                status_code = resp.getcode()
                if status_code != 200:
                    raise ProviderFailure(
                        kind=FailureKind.INTERNAL,
                        message=f"Local server returned HTTP status {status_code}.",
                        retryable=True,
                    )
                raw_bytes = resp.read()
                data = json.loads(raw_bytes.decode("utf-8"))
                return {
                    "content": data.get("response", ""),
                    "model": self._model,
                    "provider": "local",
                    "usage": {
                        "prompt_tokens": data.get("prompt_eval_count", 0),
                        "completion_tokens": data.get("eval_count", 0),
                    },
                }
        except urllib.error.URLError as e:
            raise ProviderFailure(
                kind=FailureKind.NETWORK,
                message=f"Failed to reach local endpoint at {self._endpoint}: {e}",
                retryable=True,
            ) from e
        except json.JSONDecodeError as e:
            raise ProviderFailure(
                kind=FailureKind.INTERNAL,
                message=f"Invalid JSON from local provider: {e}",
                retryable=False,
            ) from e
        except Exception as e:
            raise ProviderFailure(
                kind=FailureKind.INTERNAL,
                message=f"Unexpected error in local provider: {e}",
                retryable=False,
            ) from e

    @property
    def name(self) -> str:
        return "local"

    @property
    def capabilities(self) -> ProviderCapabilities:
        return self._capabilities
