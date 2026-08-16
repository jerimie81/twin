"""Multimodal accessible feedback formatting and acoustic cues for assisted-living."""

from __future__ import annotations

from enum import Enum
from typing import Optional

from pydantic import BaseModel, ConfigDict


class AcousticCueType(str, Enum):
    INFO = "info_chime_440hz"
    CONFIRMATION = "confirmation_chime_880hz"
    WARNING = "warning_pulse_220hz"
    MUTE_ENGAGED = "mute_click_down"
    MUTE_DISENGAGED = "mute_click_up"


class AccessibleNotification(BaseModel):
    model_config = ConfigDict(extra="forbid")

    spoken_narrative: str
    high_contrast_text: str
    acoustic_cue: AcousticCueType
    screen_reader_aria_label: str


class AccessibleFeedbackEngine:
    """Formats system notifications for diverse accessibility requirements."""

    @classmethod
    def format_status_notification(
        cls,
        event_title: str,
        details: str,
        is_warning: bool = False,
    ) -> AccessibleNotification:
        if is_warning:
            cue = AcousticCueType.WARNING
            spoken = f"Attention: {event_title}. {details}"
            hc_text = f"[!] WARNING: {event_title.upper()}\n>>> {details}"
        else:
            cue = AcousticCueType.INFO
            spoken = f"Notice: {event_title}. {details}"
            hc_text = f"[*] {event_title}\n{details}"

        aria_label = f"System alert: {event_title}. {details}"

        return AccessibleNotification(
            spoken_narrative=spoken,
            high_contrast_text=hc_text,
            acoustic_cue=cue,
            screen_reader_aria_label=aria_label,
        )
