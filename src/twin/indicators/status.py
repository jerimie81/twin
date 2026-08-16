"""Status indicators and state visualization for Project Twin."""

from __future__ import annotations

from typing import Optional

from pydantic import BaseModel, ConfigDict, Field

from ..config.settings import OperatingMode, Settings
from ..profiles.types import ProfileKind
from ..routing.types import DegradedMode


class SystemStatus(BaseModel):
    """Observable status capturing operational mode, provider, model, profile, and degraded state."""
    model_config = ConfigDict(extra="forbid")

    operating_mode: OperatingMode = Field(default=OperatingMode.ACTIVE)
    active_profile: ProfileKind = Field(default=ProfileKind.TWIN)
    provider_name: str = Field(default="mock")
    model_name: str = Field(default="mock-deterministic")
    degraded_mode: DegradedMode = Field(default=DegradedMode.NORMAL)
    cloud_routing_enabled: bool = Field(default=False)
    confidence: float = Field(default=1.0, ge=0.0, le=1.0)
    disclosure_required: bool = Field(default=False)
    disclosure_text: str = Field(default="I am an AI assistant acting on behalf of the user.")

    @classmethod
    def from_settings_and_profile(
        cls,
        settings: Settings,
        profile: ProfileKind = ProfileKind.TWIN,
        degraded_mode: DegradedMode = DegradedMode.NORMAL,
        confidence: float = 1.0,
    ) -> SystemStatus:
        disclosure_req = profile == ProfileKind.ASSISTANT
        return cls(
            operating_mode=settings.operating_mode,
            active_profile=profile,
            provider_name=settings.provider.name,
            model_name=settings.provider.model,
            degraded_mode=degraded_mode,
            cloud_routing_enabled=settings.provider.cloud_routing_enabled,
            confidence=confidence,
            disclosure_required=disclosure_req,
            disclosure_text=settings.policy.ai_disclosure_text,
        )

    def are_sensors_active(self) -> bool:
        """Sensors and microphones are unconditionally disabled in OFF or SLEEP states."""
        return self.operating_mode == OperatingMode.ACTIVE

    def get_disclosure_banner(self) -> Optional[str]:
        """Return disclosure text if required by profile or policy."""
        if self.disclosure_required or self.active_profile == ProfileKind.ASSISTANT:
            return f"[AI Disclosure] {self.disclosure_text}"
        return None

    def render_badge(self) -> str:
        """Render a concise terminal or UI status badge."""
        return (
            f"[{self.active_profile.value.upper()} | "
            f"{self.provider_name.upper()}:{self.model_name} | "
            f"MODE:{self.operating_mode.value.upper()} | "
            f"HEALTH:{self.degraded_mode.value.upper()}]"
        )
