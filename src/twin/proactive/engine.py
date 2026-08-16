"""Engine for bounded proactive assistance with reversible actions and undo support."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Callable, Optional

from ..audit.log import AuditLog
from ..audit.types import AuditEventType
from .types import ProactiveTask, TaskStatus, UndoAction

ALLOWLISTED_REVERSIBLE_ACTIONS = {
    "create_draft_reminder",
    "stage_calendar_reschedule",
    "suggest_memory_review",
    "propose_email_draft",
    "stage_note_update",
}


class ProactiveAssistanceEngine:
    """Evaluates proactive goals, manages ambiguity, and executes reversible actions."""

    def __init__(self, audit_log: Optional[AuditLog] = None) -> None:
        self.audit = audit_log or AuditLog()
        self._tasks: dict[str, ProactiveTask] = {}
        self._action_handlers: dict[str, Callable[[dict[str, Any]], dict[str, Any]]] = {}
        self._undo_handlers: dict[str, Callable[[dict[str, Any]], bool]] = {}
        self._register_default_handlers()

    def _register_default_handlers(self) -> None:
        # Default mock handlers for reversible actions
        for action in ALLOWLISTED_REVERSIBLE_ACTIONS:
            self._action_handlers[action] = lambda payload: {"status": "executed", "payload": payload}
            self._undo_handlers[action] = lambda reverse_payload: True

    def propose_task(
        self,
        goal: str,
        *,
        steps: list[str],
        ambiguity_score: float = 0.0,
        confidence: float = 1.0,
        clarification_question: Optional[str] = None,
    ) -> ProactiveTask:
        """Propose a multi-step assistance task."""
        # 1. Abstention check if confidence is too low
        if confidence < 0.60:
            task = ProactiveTask(
                goal=goal,
                status=TaskStatus.ABSTAINED,
                confidence=confidence,
                stop_reason="Abstained due to low confidence score",
            )
            self._tasks[task.task_id] = task
            self.audit.append(
                AuditEventType.POLICY_DECISION,
                actor="assistant",
                payload={"action": "proactive_task_abstained", "goal": goal, "confidence": confidence},
            )
            return task

        # 2. Ambiguity check -> request clarification
        if ambiguity_score > 0.40:
            task = ProactiveTask(
                goal=goal,
                ambiguity_score=ambiguity_score,
                clarification_question=clarification_question or f"Could you clarify the specifics for '{goal}'?",
                status=TaskStatus.CLARIFYING,
                steps=steps,
                confidence=confidence,
            )
            self._tasks[task.task_id] = task
            self.audit.append(
                AuditEventType.REVIEW_ACTION,
                actor="assistant",
                payload={"action": "clarification_requested", "task_id": task.task_id, "goal": goal},
            )
            return task

        # 3. Standard proposed task
        task = ProactiveTask(
            goal=goal,
            status=TaskStatus.PROPOSED,
            steps=steps,
            confidence=confidence,
        )
        self._tasks[task.task_id] = task
        return task

    def answer_clarification(self, task_id: str, answer: str) -> ProactiveTask:
        """Provide user answer to a clarification request."""
        task = self._get_task(task_id)
        if task.status != TaskStatus.CLARIFYING:
            raise ValueError(f"Task {task_id} is not waiting for clarification.")
        task.clarification_response = answer
        task.status = TaskStatus.PROPOSED
        task.ambiguity_score = 0.0
        return task

    def execute_step(self, task_id: str, action_name: str, payload: dict[str, Any]) -> UndoAction:
        """Execute a single allowlisted reversible step in the proactive task."""
        task = self._get_task(task_id)
        if task.status not in (TaskStatus.PROPOSED, TaskStatus.IN_PROGRESS):
            raise ValueError(f"Cannot execute steps for task in state '{task.status.value}'")

        if action_name not in ALLOWLISTED_REVERSIBLE_ACTIONS:
            raise ValueError(f"Action '{action_name}' is not in allowlisted reversible actions.")

        task.status = TaskStatus.IN_PROGRESS

        # Execute handler
        handler = self._action_handlers[action_name]
        res = handler(payload)

        # Record undo action on task stack
        undo = UndoAction(
            action_name=action_name,
            target_id=task_id,
            reverse_payload={"original_payload": payload, "result": res},
            is_reversible=True,
            executed=False,
        )
        task.undo_stack.append(undo)
        task.completed_steps.append(action_name)

        if len(task.completed_steps) >= len(task.steps):
            task.status = TaskStatus.COMPLETED
            task.completed_at = datetime.now(timezone.utc)

        self.audit.append(
            AuditEventType.REVIEW_ACTION,
            actor="assistant",
            payload={"action": "proactive_step_executed", "task_id": task_id, "step": action_name},
        )
        return undo

    def undo_task(self, task_id: str) -> list[str]:
        """Roll back all executed actions in reverse order."""
        task = self._get_task(task_id)
        undone_actions: list[str] = []

        while task.undo_stack:
            undo = task.undo_stack.pop()
            handler = self._undo_handlers.get(undo.action_name)
            if handler:
                handler(undo.reverse_payload)
            undo.executed = True
            undone_actions.append(undo.action_name)

        task.status = TaskStatus.UNDONE
        self.audit.append(
            AuditEventType.REVIEW_ACTION,
            actor="owner",
            payload={"action": "proactive_task_undone", "task_id": task_id, "undone_steps": undone_actions},
        )
        return undone_actions

    def get_task(self, task_id: str) -> Optional[ProactiveTask]:
        return self._tasks.get(task_id)

    def _get_task(self, task_id: str) -> ProactiveTask:
        if task_id not in self._tasks:
            raise KeyError(f"Task {task_id} not found")
        return self._tasks[task_id]
