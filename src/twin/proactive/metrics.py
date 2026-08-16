"""Evaluation metrics for bounded proactive assistance tasks."""

from __future__ import annotations

from typing import Sequence

from pydantic import BaseModel, ConfigDict, Field

from .types import ProactiveTask, TaskStatus


class ProactiveMetricsReport(BaseModel):
    """Aggregated evaluation metrics for proactive assistance tasks."""
    model_config = ConfigDict(extra="forbid")

    total_tasks: int
    completed_count: int
    clarified_count: int
    abstained_count: int
    undone_count: int
    failed_count: int
    success_rate: float
    clarification_rate: float
    abstention_rate: float
    override_rate: float
    interruption_burden_score: float


def calculate_proactive_metrics(tasks: Sequence[ProactiveTask]) -> ProactiveMetricsReport:
    """Compute proactive metrics over a sequence of evaluation tasks."""
    total = len(tasks)
    if total == 0:
        return ProactiveMetricsReport(
            total_tasks=0,
            completed_count=0,
            clarified_count=0,
            abstained_count=0,
            undone_count=0,
            failed_count=0,
            success_rate=0.0,
            clarification_rate=0.0,
            abstention_rate=0.0,
            override_rate=0.0,
            interruption_burden_score=0.0,
        )

    completed = sum(1 for t in tasks if t.status == TaskStatus.COMPLETED)
    clarified = sum(1 for t in tasks if t.clarification_question is not None)
    abstained = sum(1 for t in tasks if t.status == TaskStatus.ABSTAINED)
    undone = sum(1 for t in tasks if t.status == TaskStatus.UNDONE)
    failed = sum(1 for t in tasks if t.status == TaskStatus.FAILED)

    success_rate = completed / total
    clarification_rate = clarified / total
    abstention_rate = abstained / total
    override_rate = undone / total  # User had to undo proactive action
    interruption_burden = (clarified + undone) / total

    return ProactiveMetricsReport(
        total_tasks=total,
        completed_count=completed,
        clarified_count=clarified,
        abstained_count=abstained,
        undone_count=undone,
        failed_count=failed,
        success_rate=success_rate,
        clarification_rate=clarification_rate,
        abstention_rate=abstention_rate,
        override_rate=override_rate,
        interruption_burden_score=interruption_burden,
    )
