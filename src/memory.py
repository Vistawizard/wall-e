from __future__ import annotations

import json
import subprocess
from datetime import date
from pathlib import Path

from .config import LOG_PATH, MEMORY_PATH, PLANTING_DATE


def day_index(today: date | None = None) -> int:
    today = today or date.today()
    return (today - PLANTING_DATE).days


def lifecycle_stage(day: int) -> str:
    """Phase boundaries kept in sync with LIFECYCLE.md and prompts/system.md."""
    if day < 0:
        return "pre-planting"
    if day < 7:
        return "germination"
    if day < 21:
        return "seedling"
    if day < 45:
        return "vegetative"
    if day < 65:
        return "flowering"
    if day < 85:
        return "fruiting"
    return "harvest"


def append_log(entry: dict) -> None:
    LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
    with LOG_PATH.open("a") as f:
        f.write(json.dumps(entry) + "\n")


def recent_cycles(n: int = 3) -> list[dict]:
    if not LOG_PATH.exists():
        return []
    lines = LOG_PATH.read_text().splitlines()
    return [json.loads(line) for line in lines[-n:]]


def load_summary() -> str:
    if not MEMORY_PATH.exists():
        return "(no prior history yet)"
    return MEMORY_PATH.read_text()


def cycle_count() -> int:
    if not LOG_PATH.exists():
        return 0
    return sum(1 for _ in LOG_PATH.open())


_SUMMARY_SYSTEM = (
    "You compress a biodome experiment log into a running memory summary. "
    "Preserve significant events, anomalies, decisions, and trends. "
    "Drop routine cycles. Keep under 500 words. Markdown allowed."
)


def update_summary() -> None:
    """Compress the local JSONL log into a markdown summary. Uses Claude Code
    via subprocess (no API key)."""
    if not LOG_PATH.exists():
        return

    log_text = LOG_PATH.read_text()
    prior_summary = load_summary()
    today = date.today()
    day = day_index(today)

    user_msg = (
        f"Today is {today.isoformat()} (day {day} since planting).\n\n"
        f"## Prior summary\n{prior_summary}\n\n"
        f"## Full log (JSONL)\n{log_text}\n\n"
        "Produce an updated running summary in markdown."
    )

    result = subprocess.run(
        [
            "claude", "-p", user_msg,
            "--append-system-prompt", _SUMMARY_SYSTEM,
            "--output-format", "text",
        ],
        capture_output=True,
        text=True,
        timeout=180,
    )
    if result.returncode != 0:
        return
    text = result.stdout.strip()
    MEMORY_PATH.parent.mkdir(parents=True, exist_ok=True)
    MEMORY_PATH.write_text(text)
