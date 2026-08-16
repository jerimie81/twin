"""Configuration module for Project Twin.

Defines configuration models with safe offline defaults, explicit provider
selection, and strict separation of secrets from durable memory.
"""

from __future__ import annotations

import os
from enum import Enum
from pathlib import Path
from typing import Any, Optional

from pydantic import BaseModel, ConfigDict, Field


class OperatingMode(str, Enum):
    ACTIVE = "active"
    SLEEP = "sleep"
    OFF = "off"
    MIGRATION = "migration"


class ProviderSettings(BaseModel):
    """Configuration for inference providers."""
    model_config = ConfigDict(extra="forbid")

    name: str = Field(default="mock", description="Provider name: mock, local, cloud, hybrid")
    model: str = Field(default="mock-deterministic", description="Model identifier")
    endpoint: Optional[str] = Field(default=None, description="Local or primary endpoint URL")
    cloud_endpoint: Optional[str] = Field(default=None, description="Cloud endpoint URL for hybrid")
    cloud_api_key: Optional[str] = Field(default=None, description="Cloud API key (kept in-memory only)")
    cloud_routing_enabled: bool = Field(default=False, description="User-authorized cloud routing flag")
    timeout_seconds: float = Field(default=30.0, ge=1.0, le=300.0)


class StorageSettings(BaseModel):
    """Storage and filesystem paths."""
    model_config = ConfigDict(extra="forbid")

    data_dir: Path = Field(default=Path("./data"))
    db_name: str = Field(default="twin.db")
    audit_file: str = Field(default="audit.jsonl")


class PolicySettings(BaseModel):
    """Policy engine configuration."""
    model_config = ConfigDict(extra="forbid")

    default_jurisdiction: str = Field(default="US")
    require_approval_for_external: bool = Field(default=True)
    fail_closed: bool = Field(default=True)
    ai_disclosure_text: str = Field(
        default="I am an AI assistant acting on behalf of the user.",
        description="Mandatory disclosure text for Assistant external communication."
    )


class Settings(BaseModel):
    """Root configuration for Project Twin.
    
    Defaults to 100% offline, local-only operation with MockProvider.
    """
    model_config = ConfigDict(extra="forbid")

    operating_mode: OperatingMode = Field(default=OperatingMode.ACTIVE)
    provider: ProviderSettings = Field(default_factory=ProviderSettings)
    storage: StorageSettings = Field(default_factory=StorageSettings)
    policy: PolicySettings = Field(default_factory=PolicySettings)
    debug: bool = Field(default=False)

    @classmethod
    def from_env(cls) -> Settings:
        """Construct settings with environment variable overrides."""
        provider_name = os.environ.get("TWIN_PROVIDER", "mock").lower()
        model_name = os.environ.get("TWIN_MODEL", "mock-deterministic" if provider_name == "mock" else "default")
        endpoint = os.environ.get("TWIN_ENDPOINT")
        cloud_endpoint = os.environ.get("TWIN_CLOUD_ENDPOINT")
        cloud_api_key = os.environ.get("TWIN_CLOUD_API_KEY")
        cloud_routing = os.environ.get("TWIN_CLOUD_ROUTING_ENABLED", "0").lower() in ("1", "true", "yes")

        provider = ProviderSettings(
            name=provider_name,
            model=model_name,
            endpoint=endpoint,
            cloud_endpoint=cloud_endpoint,
            cloud_api_key=cloud_api_key,
            cloud_routing_enabled=cloud_routing,
        )

        data_dir_str = os.environ.get("TWIN_DATA_DIR")
        data_dir = Path(data_dir_str) if data_dir_str else Path("./data")
        storage = StorageSettings(data_dir=data_dir)

        mode_str = os.environ.get("TWIN_OPERATING_MODE", "active").lower()
        mode = OperatingMode(mode_str) if mode_str in OperatingMode._value2member_map_ else OperatingMode.ACTIVE

        return cls(
            operating_mode=mode,
            provider=provider,
            storage=storage,
            policy=PolicySettings(),
            debug=os.environ.get("TWIN_DEBUG", "0") in ("1", "true", "yes"),
        )
