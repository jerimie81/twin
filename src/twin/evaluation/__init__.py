"""Evaluation package: datasets, perception metrics, adversarial red-teaming, and perturbation benchmarking."""

from .adversarial_fuzzer import (
    AdversarialPayload,
    AdversarialRedTeamRunner,
    FuzzReport,
)
from .datasets import (
    DatasetCard,
    SceneSample,
    get_default_staged_dataset_card,
    get_staged_benchmark_samples,
)
from .perception_metrics import (
    PerceptionEvaluationReport,
    evaluate_perception_benchmark,
)
from .perturbation import (
    PerturbationResult,
    TelemetryPerturbationEngine,
)

__all__ = [
    "AdversarialPayload",
    "AdversarialRedTeamRunner",
    "DatasetCard",
    "FuzzReport",
    "PerceptionEvaluationReport",
    "PerturbationResult",
    "SceneSample",
    "TelemetryPerturbationEngine",
    "evaluate_perception_benchmark",
    "get_default_staged_dataset_card",
    "get_staged_benchmark_samples",
]
