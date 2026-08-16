from twin.memory.retrieval import can_profile_access_scope
from twin.memory.types import ProfileScope
from twin.profiles.types import (
    DEFAULT_ASSISTANT_PROFILE,
    DEFAULT_TWIN_PROFILE,
    ProfileKind,
    ProfilePrompt,
    ProfileRegistry,
)


def test_default_profiles_isolation():
    twin_config = DEFAULT_TWIN_PROFILE
    assistant_config = DEFAULT_ASSISTANT_PROFILE

    assert twin_config.kind == ProfileKind.TWIN
    assert twin_config.disclosure_required is False
    assert "twin" in twin_config.allowed_memory_scopes
    assert "shared" in twin_config.allowed_memory_scopes

    assert assistant_config.kind == ProfileKind.ASSISTANT
    assert assistant_config.disclosure_required is True
    assert "twin" not in assistant_config.allowed_memory_scopes
    assert "shared" in assistant_config.allowed_memory_scopes


def test_profile_scope_access_invariants():
    # Twin can access TWIN and SHARED, but not ASSISTANT
    assert can_profile_access_scope(ProfileKind.TWIN, ProfileScope.TWIN) is True
    assert can_profile_access_scope(ProfileKind.TWIN, ProfileScope.SHARED) is True
    assert can_profile_access_scope(ProfileKind.TWIN, ProfileScope.ASSISTANT) is False

    # Assistant can access ASSISTANT and SHARED, but NEVER TWIN (private memories)
    assert can_profile_access_scope(ProfileKind.ASSISTANT, ProfileScope.TWIN) is False
    assert can_profile_access_scope(ProfileKind.ASSISTANT, ProfileScope.SHARED) is True
    assert can_profile_access_scope(ProfileKind.ASSISTANT, ProfileScope.ASSISTANT) is True


def test_profile_prompt_registry():
    registry = ProfileRegistry()
    prompt = ProfilePrompt(
        profile=ProfileKind.TWIN,
        name="daily_greeting",
        version="1.0.0",
        template="Hello {name}, how are you today?",
    )
    registry.register_prompt(prompt)

    retrieved = registry.get_prompt(ProfileKind.TWIN, "daily_greeting")
    assert retrieved is not None
    assert retrieved.render(name="Redrum") == "Hello Redrum, how are you today?"

    assert registry.get_prompt(ProfileKind.ASSISTANT, "daily_greeting") is None
    assert len(registry.list_prompts(ProfileKind.TWIN)) == 1
