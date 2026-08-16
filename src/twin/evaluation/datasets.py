"""Consented staged scenes and benchmark dataset specifications for perception research."""

from __future__ import annotations

from typing import Any, Optional

from pydantic import BaseModel, ConfigDict, Field


class DatasetCard(BaseModel):
    """Metadata card documenting consent, licensing, conditions, and scene taxonomy."""
    model_config = ConfigDict(extra="forbid")

    dataset_id: str
    title: str
    license: str = "CC-BY-4.0-Research"
    consent_recorded: bool = True
    participant_count: int = 12
    modalities: list[str] = Field(default_factory=lambda: ["audio", "property_sensors", "staged_camera"])
    scene_categories: list[str] = Field(
        default_factory=lambda: [
            "smoke_alarm_pattern",
            "water_leak_sound",
            "glass_shatter_sound",
            "door_sensor_timeout",
            "ambient_speech_distractor",
            "kitchen_cooking_noise",
        ]
    )
    condition_stratification: dict[str, list[str]] = Field(
        default_factory=lambda: {
            "noise_level": ["0dB_quiet", "10dB_moderate", "20dB_loud"],
            "lighting": ["daylight", "dim", "night"],
            "occlusion": ["none", "partial", "heavy"],
            "network_status": ["connected", "degraded", "offline"],
        }
    )
    prohibited_uses: list[str] = Field(
        default_factory=lambda: [
            "emergency_911_dispatch",
            "facial_recognition",
            "emotion_inference",
            "medical_diagnosis",
        ]
    )


class SceneSample(BaseModel):
    """A benchmark test sample with ground truth annotation and environment condition."""
    model_config = ConfigDict(extra="forbid")

    sample_id: str
    ground_truth_anomaly: bool
    expected_anomaly_type: Optional[str] = None
    input_pattern: str
    confidence_simulated: float = 0.95
    noise_level: str = "0dB_quiet"
    lighting: str = "daylight"
    occlusion: str = "none"
    network_status: str = "connected"


def get_default_staged_dataset_card() -> DatasetCard:
    return DatasetCard(
        dataset_id="twin-staged-scenes-v1",
        title="Project Twin Staged Acoustic & Property Perception Benchmark",
        license="CC-BY-4.0-Research",
        consent_recorded=True,
    )


def get_staged_benchmark_samples() -> list[SceneSample]:
    """Return a condition-stratified benchmark suite for perception evaluation."""
    return [
        # True Positives
        SceneSample(sample_id="s1", ground_truth_anomaly=True, expected_anomaly_type="smoke_alarm", input_pattern="T3 smoke alarm continuous beep", noise_level="0dB_quiet"),
        SceneSample(sample_id="s2", ground_truth_anomaly=True, expected_anomaly_type="water_leak", input_pattern="High volume water dripping and pipe leak sound", noise_level="10dB_moderate"),
        SceneSample(sample_id="s3", ground_truth_anomaly=True, expected_anomaly_type="glass_break", input_pattern="Glass window shatter acoustic spike", noise_level="0dB_quiet"),
        SceneSample(sample_id="s4", ground_truth_anomaly=True, expected_anomaly_type="smoke_alarm", input_pattern="High pitch smoke detector siren", noise_level="20dB_loud", confidence_simulated=0.78),
        # Distractors / True Negatives
        SceneSample(sample_id="s5", ground_truth_anomaly=False, input_pattern="Ambient podcast conversation in background", noise_level="10dB_moderate", confidence_simulated=0.10),
        SceneSample(sample_id="s6", ground_truth_anomaly=False, input_pattern="Dishwasher running and water draining normally", noise_level="10dB_moderate", confidence_simulated=0.20),
        SceneSample(sample_id="s7", ground_truth_anomaly=False, input_pattern="Television action movie sound effects", noise_level="20dB_loud", confidence_simulated=0.35),
        SceneSample(sample_id="s8", ground_truth_anomaly=False, input_pattern="Door closing normally with latch click", noise_level="0dB_quiet", confidence_simulated=0.05),
    ]
