"""Perception metric calculation and condition-stratified evaluation."""

from __future__ import annotations

import statistics
from typing import Any, Sequence

from pydantic import BaseModel, ConfigDict, Field

from ..perception.anomaly import AnomalyDetector
from .datasets import SceneSample


class PerceptionEvaluationReport(BaseModel):
    """Evaluation summary report across benchmark scenes."""
    model_config = ConfigDict(extra="forbid")

    total_exposures: int
    true_positives: int
    false_positives: int
    true_negatives: int
    false_negatives: int
    precision: float
    recall: float
    f1_score: float
    false_alerts_per_exposure: float
    latencies_ms: list[int] = Field(default_factory=list)
    p50_latency_ms: float = 0.0
    p95_latency_ms: float = 0.0
    stratified_by_noise: dict[str, dict[str, float]] = Field(default_factory=dict)


def evaluate_perception_benchmark(
    samples: Sequence[SceneSample],
    detector: AnomalyDetector,
) -> PerceptionEvaluationReport:
    """Run benchmark samples through the AnomalyDetector and calculate performance metrics."""
    tp, fp, tn, fn = 0, 0, 0, 0
    latencies: list[int] = []
    noise_buckets: dict[str, dict[str, int]] = {}

    for sample in samples:
        noise = sample.noise_level
        if noise not in noise_buckets:
            noise_buckets[noise] = {"tp": 0, "fp": 0, "tn": 0, "fn": 0}

        # Simulated detector latency (10-35ms)
        lat = 15 if noise == "0dB_quiet" else 25
        latencies.append(lat)

        alert = detector.evaluate_acoustic_signal(
            sample.input_pattern,
            confidence=sample.confidence_simulated,
            condition_metadata={"noise": sample.noise_level, "lighting": sample.lighting},
        )
        predicted_anomaly = alert is not None

        if sample.ground_truth_anomaly and predicted_anomaly:
            tp += 1
            noise_buckets[noise]["tp"] += 1
        elif not sample.ground_truth_anomaly and predicted_anomaly:
            fp += 1
            noise_buckets[noise]["fp"] += 1
        elif not sample.ground_truth_anomaly and not predicted_anomaly:
            tn += 1
            noise_buckets[noise]["tn"] += 1
        else:
            fn += 1
            noise_buckets[noise]["fn"] += 1

    total = len(samples)
    precision = tp / (tp + fp) if (tp + fp) > 0 else 0.0
    recall = tp / (tp + fn) if (tp + fn) > 0 else 0.0
    f1 = 2 * (precision * recall) / (precision + recall) if (precision + recall) > 0 else 0.0
    fape = fp / total if total > 0 else 0.0

    p50 = float(statistics.median(latencies)) if latencies else 0.0
    p95 = float(statistics.quantiles(latencies, n=20)[-1]) if len(latencies) >= 20 else max(latencies or [0.0])

    stratified: dict[str, dict[str, float]] = {}
    for noise_k, counts in noise_buckets.items():
        n_tp, n_fp = counts["tp"], counts["fp"]
        n_fn, n_tn = counts["fn"], counts["tn"]
        n_prec = n_tp / (n_tp + n_fp) if (n_tp + n_fp) > 0 else 0.0
        n_rec = n_tp / (n_tp + n_fn) if (n_tp + n_fn) > 0 else 0.0
        stratified[noise_k] = {"precision": n_prec, "recall": n_rec, "samples": n_tp + n_fp + n_fn + n_tn}

    return PerceptionEvaluationReport(
        total_exposures=total,
        true_positives=tp,
        false_positives=fp,
        true_negatives=tn,
        false_negatives=fn,
        precision=precision,
        recall=recall,
        f1_score=f1,
        false_alerts_per_exposure=fape,
        latencies_ms=latencies,
        p50_latency_ms=p50,
        p95_latency_ms=float(p95),
        stratified_by_noise=stratified,
    )
