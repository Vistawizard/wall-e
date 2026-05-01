"""Builds the cycle context, calls Claude Code via subprocess, parses the
Decision JSON. This module replaces the Anthropic API client — auth comes
from the user's local Claude Code subscription, no API key needed."""

from __future__ import annotations

from datetime import datetime
from pathlib import Path

from pydantic import BaseModel, Field, ValidationError

from .claude_runner import ClaudeRunnerError, extract_json, reason
from .memory import day_index, lifecycle_stage, load_summary, recent_cycles


class Decision(BaseModel):
    lamp_on: bool = Field(description="Whether the grow lamp should be on after this cycle.")
    fan_on: bool = Field(
        description=(
            "Whether the circulation fan should be on after this cycle. Use it for air "
            "movement (mold prevention) and during flowering to vibrate flowers for pollen "
            "release. Pulse it during the lamp-on photoperiod, not 24/7."
        ),
    )
    pump_on_seconds: float = Field(
        default=0.0,
        ge=0.0,
        le=30.0,
        description=(
            "Seconds to run the water pump this cycle. 0 = no watering. The FIT0910 "
            "pump delivers ~25 mL/sec at 5V (5s = ~125 mL). Hard cap is 30s. Be "
            "conservative — overwatering kills seedlings. The Pi automatically skips "
            "pumping if the float switch reports the reservoir is empty."
        ),
    )
    notes_for_memory: str = Field(
        default="",
        description="Observations to carry into the long-term running summary.",
    )
    assessment: str = Field(description="One-paragraph current plant-health read.")


def _build_user_message(sensors: dict, device_state: dict) -> str:
    today = datetime.now().date()
    day = day_index(today)
    stage = lifecycle_stage(day)
    history = recent_cycles(3)
    summary = load_summary()

    return (
        f"## Current cycle — {datetime.now().isoformat(timespec='seconds')}\n"
        f"- Day since planting: {day}\n"
        f"- Expected lifecycle stage: {stage}\n\n"
        f"## Sensor readings\n```json\n{sensors}\n```\n\n"
        f"## Device state (before this cycle's decision)\n```json\n{device_state}\n```\n\n"
        f"## Last 3 cycles\n```json\n{history}\n```\n\n"
        f"## Long-term memory summary\n{summary}\n\n"
        "Now produce your Decision as a single JSON object matching the schema. "
        "No prose outside the JSON."
    )


def decide(sensors: dict, device_state: dict, image_path: Path) -> Decision:
    user_msg = _build_user_message(sensors, device_state)
    raw = reason(user_msg, image_path)
    payload = extract_json(raw)
    try:
        return Decision(**payload)
    except ValidationError as e:
        raise ClaudeRunnerError(f"Decision schema validation failed: {e}\nRaw: {raw[:300]}")
