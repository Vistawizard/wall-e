"""The brain. Runs on the Mac Studio. Each invocation does one cycle:
fetches sensor state from the Pi over HTTP, asks Claude Code (via
subscription, no API key) what to do, posts the decision back to the Pi,
logs everything, and pushes to the GitHub Pages dashboard.

Run it once with `python -m src.brain --once`, or schedule via launchd
(see `deploy/walle-brain.plist`)."""

from __future__ import annotations

import argparse
import time
import traceback
from datetime import datetime
from pathlib import Path

from . import pi_client
from .claude_loop import decide
from .config import (
    BRAIN_INTERVAL_SECONDS,
    DATA_DIR,
    IMAGES_DIR,
    SUMMARIZE_EVERY_N_CYCLES,
)
from .memory import (
    append_log,
    cycle_count,
    day_index,
    lifecycle_stage,
    update_summary,
)
from .poet import maybe_write_yesterdays_poem
from .publish import publish

LOCAL_IMAGE = DATA_DIR / "images" / "current_cycle.jpg"


def run_one_cycle() -> None:
    started_at = datetime.now().isoformat(timespec="seconds")
    print(f"[{started_at}] cycle starting")

    state = pi_client.fetch_state()
    print(f"  sensors: {state['sensors']}")
    print(f"  device:  {state['device_state']}")

    timestamp_filename = datetime.now().strftime("%Y%m%dT%H%M%S") + ".jpg"
    image_path = IMAGES_DIR / timestamp_filename
    pi_client.save_image(state, image_path)
    pi_client.save_image(state, LOCAL_IMAGE)
    print(f"  image:   {image_path.name}")

    decision = decide(
        sensors=state["sensors"],
        device_state=state["device_state"],
        image_path=LOCAL_IMAGE,
    )
    print(f"  lamp:    {state['device_state']['lamp_on']} -> {decision.lamp_on}")
    print(f"  fan:     {state['device_state']['fan_on']} -> {decision.fan_on}")
    print(
        f"  pump:    {decision.pump_on_seconds:.1f}s "
        f"(~{decision.pump_on_seconds * 25:.0f} mL)"
    )

    actuated = pi_client.apply_decision(
        lamp_on=decision.lamp_on,
        fan_on=decision.fan_on,
        pump_seconds=decision.pump_on_seconds,
    )
    if actuated.get("water_level_ok") is False and decision.pump_on_seconds > 0:
        print("  ⚠️  pump skipped on Pi side: reservoir empty")

    today = datetime.now().date()
    entry = {
        "timestamp": started_at,
        "day": day_index(today),
        "stage": lifecycle_stage(day_index(today)),
        "image": image_path.name,
        "sensors": state["sensors"],
        "device_state_before": state["device_state"],
        "decision": decision.model_dump(),
        "executed": actuated.get("executed", {}),
    }
    append_log(entry)
    print(f"  notes:   {decision.notes_for_memory[:100]}")

    poem_path = maybe_write_yesterdays_poem()
    if poem_path:
        print(f"  poem:    wrote {poem_path.name}")

    publish(entry, image_path)
    print("  pushed to dashboard")

    if cycle_count() % SUMMARIZE_EVERY_N_CYCLES == 0:
        print("  summarizing memory...")
        update_summary()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--once", action="store_true", help="Run one cycle and exit (default for launchd)")
    parser.add_argument("--loop", action="store_true", help="Run forever, sleeping between cycles")
    args = parser.parse_args()

    if args.loop:
        while True:
            try:
                run_one_cycle()
            except Exception:
                traceback.print_exc()
            time.sleep(BRAIN_INTERVAL_SECONDS)
        return

    run_one_cycle()


if __name__ == "__main__":
    main()
