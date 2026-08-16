from twin.evaluation.datasets import get_default_staged_dataset_card, get_staged_benchmark_samples
from twin.evaluation.perception_metrics import evaluate_perception_benchmark
from twin.perception.anomaly import AnomalyDetector


def test_dataset_card_and_staged_samples():
    card = get_default_staged_dataset_card()
    assert card.consent_recorded is True
    assert "emergency_911_dispatch" in card.prohibited_uses

    samples = get_staged_benchmark_samples()
    assert len(samples) >= 8
    anomalies = [s for s in samples if s.ground_truth_anomaly]
    distractors = [s for s in samples if not s.ground_truth_anomaly]
    assert len(anomalies) > 0
    assert len(distractors) > 0


def test_perception_benchmark_metrics():
    samples = get_staged_benchmark_samples()
    detector = AnomalyDetector(confidence_threshold=0.70)
    report = evaluate_perception_benchmark(samples, detector)

    assert report.total_exposures == len(samples)
    assert report.true_positives > 0
    assert report.true_negatives > 0
    assert report.precision >= 0.75
    assert report.recall >= 0.75
    assert report.f1_score >= 0.75
    assert report.false_alerts_per_exposure <= 0.25
    assert report.p50_latency_ms > 0
    assert "0dB_quiet" in report.stratified_by_noise
