"""Provider factory. Returns the provider selected by configuration.

The factory is the only place the rest of the system touches provider
selection. Configuration drives the choice; nothing else.
"""

from __future__ import annotations

from typing import Optional

from ..config.settings import Settings
from .base import Provider
from .cloud import CloudProvider
from .hybrid import HybridProvider
from .local import LocalProvider
from .mock import MockProvider

_PROVIDERS: dict[str, type[Provider]] = {
    "mock": MockProvider,
    "local": LocalProvider,
    "cloud": CloudProvider,
    "hybrid": HybridProvider,
}


def list_available() -> list[str]:
    return sorted(_PROVIDERS.keys())


def build(settings: Settings) -> Provider:
    """Construct the provider selected by ``settings``.

    Falls back to ``mock`` when the configured provider name is unknown so
    that the system never silently picks a different backend. The fallback
    is itself logged as a provider-fail-closed event by callers.
    """
    name = settings.provider.name.lower()
    cls = _PROVIDERS.get(name)
    if cls is None:
        raise ValueError(f"Unknown provider: {name!r}")
    if name == "mock":
        return cls()
    if name == "local":
        return cls(model=settings.provider.model, endpoint=settings.provider.endpoint)
    if name == "cloud":
        # Never read the key from anywhere except the settings; the settings
        # object is responsible for sourcing it from the environment.
        return cls(
            model=settings.provider.model,
            api_key=settings.provider.cloud_api_key,
            endpoint=settings.provider.endpoint,
        )
    if name == "hybrid":
        return cls(
            local_endpoint=settings.provider.endpoint,
            cloud_endpoint=settings.provider.cloud_endpoint,
            cloud_api_key=settings.provider.cloud_api_key,
            model=settings.provider.model,
        )
    raise ValueError(f"Unhandled provider: {name!r}")


def build_mock() -> MockProvider:
    """Convenience for tests."""
    return MockProvider()
