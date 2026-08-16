"""Proactive assistance package."""

from .engine import ALLOWLISTED_REVERSIBLE_ACTIONS, ProactiveAssistanceEngine
from .metrics import ProactiveMetricsReport, calculate_proactive_metrics
from .types import ProactiveTask, TaskCorpusItem, TaskStatus, UndoAction

__all__ = [
    "ALLOWLISTED_REVERSIBLE_ACTIONS",
    "ProactiveAssistanceEngine",
    "ProactiveMetricsReport",
    "ProactiveTask",
    "TaskCorpusItem",
    "TaskStatus",
    "UndoAction",
    "calculate_proactive_metrics",
]
