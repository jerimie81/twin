"""Profile plane: Twin vs Assistant namespaces.

Profiles give Twin (warm, owner-facing) and Assistant (clearly AI, external
work) isolated prompts, retrieval filters, voices, permissions, and audit
identities. Profiles do not share retrieval by default.
"""

from __future__ import annotations

from enum import Enum
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class ProfileKind(str, Enum):
    TWIN = "twin"
    ASSISTANT = "assistant"


class ProfilePrompt(BaseModel):
    """A versioned prompt template bound to a profile kind."""
    model_config = ConfigDict(extra="forbid")

    profile: ProfileKind
    name: str
    version: str
    template: str
    description: str = ""

    def render(self, **vars: str) -> str:
        return self.template.format(**vars)


class ProfileConfig(BaseModel):
    """Static configuration for a profile."""
    model_config = ConfigDict(extra="forbid")

    kind: ProfileKind
    display_name: str
    voice_id: str
    disclosure_required: bool = True
    can_cross_retrieve: bool = False
    allowed_memory_scopes: list[str] = Field(default_factory=list)
    notes: str = ""


# Built-in defaults. These are the only profile configs that exist until the
# user creates a custom one.
DEFAULT_TWIN_PROFILE = ProfileConfig(
    kind=ProfileKind.TWIN,
    display_name="Twin",
    voice_id="twin-default",
    disclosure_required=False,
    can_cross_retrieve=False,
    allowed_memory_scopes=["twin", "shared"],
    notes="Owner-facing profile. Familiar, warm, and personalized.",
)

DEFAULT_ASSISTANT_PROFILE = ProfileConfig(
    kind=ProfileKind.ASSISTANT,
    display_name="Assistant",
    voice_id="assistant-default",
    disclosure_required=True,
    can_cross_retrieve=False,
    allowed_memory_scopes=["shared"],
    notes="External-facing AI. Always disclosed. No private Twin memories.",
)

DEFAULT_PROFILES: dict[ProfileKind, ProfileConfig] = {
    ProfileKind.TWIN: DEFAULT_TWIN_PROFILE,
    ProfileKind.ASSISTANT: DEFAULT_ASSISTANT_PROFILE,
}


class ProfileRegistry:
    """In-memory registry of profile configurations and prompts."""

    def __init__(self) -> None:
        self._configs: dict[ProfileKind, ProfileConfig] = dict(DEFAULT_PROFILES)
        self._prompts: dict[tuple[ProfileKind, str], ProfilePrompt] = {}

    def get(self, kind: ProfileKind) -> ProfileConfig:
        return self._configs[kind]

    def register_prompt(self, prompt: ProfilePrompt) -> None:
        self._prompts[(prompt.profile, prompt.name)] = prompt

    def get_prompt(self, profile: ProfileKind, name: str) -> Optional[ProfilePrompt]:
        return self._prompts.get((profile, name))

    def list_prompts(self, profile: ProfileKind) -> list[ProfilePrompt]:
        return [p for (k, _), p in self._prompts.items() if k == profile]
