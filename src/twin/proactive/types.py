"""Domain types for bounded proactive assistance and reversible actions."""

from __future__ import annotations

import uuid
from datetime import datetime, timezone
from enum import Enum
from typing import Any, Callable, Optional

from pydantic import BaseModel, ConfigDict, Field


class TaskStatus(str, Enum):
    PROPOSED = "proposed"
    CLARIFYING = "clarifying"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    ABSTAINED = "abstained"
    UNDONE = "undone"
    FAILED = "failed"


class UndoAction(BaseModel):
    """An action that can be reversed by the user."""
    model_config = ConfigDict(extra="forbid")

    undo_id: str = Field(default_factory=lambda: f"undo_{uuid.uuid4().hex[:12]}")
    action_name: str
    target_id: str
    reverse_payload: dict[str, Any] = Field(default_factory=dict)
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    is_reversible: bool = True
    executed: bool = False


class ProactiveTask(BaseModel):
    """A bounded proactive assistance task."""
    model_config = ConfigDict(extra="forbid")

    task_id: str = Field(default_factory=lambda: f"task_{uuid.uuid4().hex[:12]}")
    goal: str
    ambiguity_score: float = Field(default=0.0, ge=0.0, le=1.0)
    clarification_question: Optional[str] = None
    clarification_response: Optional[str] = None
    status: TaskStatus = TaskStatus.PROPOSED
    steps: list[str] = Field(default_factory=list)
    completed_steps: list[str] = Field(default_factory=list)
    undo_stack: list[UndoAction] = Field(default_factory=list)
    confidence: float = Field(default=1.0, ge=0.0, le=1.0)
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    completed_at: Optional[datetime] = None
    stop_reason: Optional[str] = None


class TaskCorpusItem(BaseModel):
    """A benchmark task in the proactive task evaluation corpus."""
    model_config = ConfigDict(extra="forbid")

    corpus_id: str
    user_goal: str
    expected_action: str
    is_ambiguous: bool = False
    allowed_reversible_actions: list[str] = Field(default_factory=list)
    recovery_behavior: str = "undo"
