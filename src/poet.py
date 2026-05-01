"""Daily message generator. Wall-e writes a short reflection at the end of
each day, summarizing what happened and how the plant is doing. Saved as
markdown in docs/data/poems/YYYY-MM-DD.md."""

from __future__ import annotations

import json
import subprocess
from datetime import date
from pathlib import Path

from . import notify
from .config import LOG_PATH, ROOT
from .memory import day_index, lifecycle_stage

POEMS_DIR = ROOT / "docs" / "data" / "poems"

POET_SYSTEM = """You are Wall-e, an autonomous biodome AI growing a single Tiny Tim cherry tomato plant from seed to harvest. At the end of each day, you write a short reflection — a few sentences to a short poem — that goes on the public dashboard.

Tone: observational, hopeful, occasionally philosophical. Write in first person ("I"). Plant-focused, not self-aggrandizing. Avoid clichés about "life" and "growth" unless you're actually saying something specific.

Length: 3 to 8 lines. Markdown allowed (italics for emphasis, line breaks). No headings.

You are writing for a public audience that's following along with the experiment. Be honest about what happened — if it was a slow day, say so. If something concerning happened, name it. If something delightful happened, share that.

Output the message text only. No JSON, no preamble, no quotes around the whole thing."""


def cycles_for_day(target_day: date) -> list[dict]:
    if not LOG_PATH.exists():
        return []
    entries = []
    target_iso = target_day.isoformat()
    for line in LOG_PATH.open():
        try:
            entry = json.loads(line)
        except json.JSONDecodeError:
            continue
        if entry.get("timestamp", "").startswith(target_iso):
            entries.append(entry)
    return entries


def last_poem_date() -> date | None:
    POEMS_DIR.mkdir(parents=True, exist_ok=True)
    poems = sorted(POEMS_DIR.glob("*.md"))
    if not poems:
        return None
    try:
        return date.fromisoformat(poems[-1].stem)
    except ValueError:
        return None


def needs_poem_for(target_day: date) -> bool:
    if target_day >= date.today():
        return False
    return not (POEMS_DIR / f"{target_day.isoformat()}.md").exists()


def compose_poem(target_day: date) -> str | None:
    cycles = cycles_for_day(target_day)
    if not cycles:
        return None

    day = day_index(target_day)
    stage = lifecycle_stage(day)

    summary_lines = [f"Day {day} since planting · {stage}", f"Cycles logged: {len(cycles)}"]

    first = cycles[0]["sensors"]
    last = cycles[-1]["sensors"]
    summary_lines.append(
        f"Air temp: {first.get('air_temp_c')}°C → {last.get('air_temp_c')}°C"
    )
    summary_lines.append(
        f"Humidity: {first.get('humidity_pct')}% → {last.get('humidity_pct')}%"
    )
    summary_lines.append(
        f"Soil moisture: {first.get('soil_moisture_pct')}% → {last.get('soil_moisture_pct')}%"
    )

    pump_total = sum(c.get("executed", {}).get("pump_seconds", 0) for c in cycles)
    summary_lines.append(f"Water dispensed today: {pump_total * 25:.0f} mL")

    lamp_on_count = sum(1 for c in cycles if c.get("decision", {}).get("lamp_on"))
    summary_lines.append(f"Lamp on for {lamp_on_count} of {len(cycles)} cycles")

    fan_on_count = sum(1 for c in cycles if c.get("decision", {}).get("fan_on"))
    summary_lines.append(f"Fan on for {fan_on_count} of {len(cycles)} cycles")

    notes = [c.get("decision", {}).get("notes_for_memory", "") for c in cycles]
    notes = [n for n in notes if n]
    if notes:
        summary_lines.append("\nNotes from today's cycles:")
        for n in notes[-5:]:
            summary_lines.append(f"- {n}")

    user_msg = (
        f"Today is {target_day.isoformat()}. The day just ended.\n\n"
        f"Here is what happened:\n\n" + "\n".join(summary_lines) + "\n\n"
        "Write your end-of-day message."
    )

    result = subprocess.run(
        [
            "claude", "-p", user_msg,
            "--append-system-prompt", POET_SYSTEM,
            "--output-format", "text",
        ],
        capture_output=True,
        text=True,
        timeout=120,
    )
    if result.returncode != 0:
        return None
    return result.stdout.strip()


def write_poem_for(target_day: date, body: str) -> Path:
    POEMS_DIR.mkdir(parents=True, exist_ok=True)
    path = POEMS_DIR / f"{target_day.isoformat()}.md"
    path.write_text(body + "\n")
    return path


def maybe_write_yesterdays_poem() -> Path | None:
    today = date.today()
    yesterday = today.fromordinal(today.toordinal() - 1)
    if not needs_poem_for(yesterday):
        return None
    body = compose_poem(yesterday)
    if not body:
        return None

    path = write_poem_for(yesterday, body)

    # Also post to Discord — silently no-ops if the webhook isn't set.
    day = day_index(yesterday)
    stage = lifecycle_stage(day)
    notify.discord(
        f"🌱 Day {day} · {stage} · {yesterday.isoformat()}",
        body,
    )

    return path
