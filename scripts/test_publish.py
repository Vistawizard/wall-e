"""Mac-side: runs the dashboard publish path with a fake cycle entry. No
Claude call, no Pi call — purely tests that docs/data/ updates and the
git push works."""

from __future__ import annotations

import shutil
from datetime import datetime
from pathlib import Path

from src.config import IMAGES_DIR, ROOT
from src.publish import publish

PLACEHOLDER = ROOT / "scripts" / "_placeholder.jpg"


def _make_placeholder() -> Path:
    if PLACEHOLDER.exists():
        return PLACEHOLDER
    # Smallest valid JPEG (1×1 black pixel)
    payload = bytes.fromhex(
        "ffd8ffe000104a46494600010100000100010000ffdb0043000806060706"
        "0506080707070909080a0c140d0c0b0b0c1912130f141d1a1f1e1d1a1c1c"
        "20242e2720222c231c1c2837292c30313434341f27393d38323c2e333432"
        "ffc0000b0801000100010111000000ffd9"
    )
    PLACEHOLDER.write_bytes(payload)
    return PLACEHOLDER


def main() -> None:
    src_image = _make_placeholder()
    target = IMAGES_DIR / "test_publish.jpg"
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src_image, target)

    now = datetime.now().isoformat(timespec="seconds")
    fake_entry = {
        "timestamp": now,
        "day": 0,
        "stage": "pre-planting",
        "image": target.name,
        "sensors": {
            "air_temp_c": 22.5,
            "humidity_pct": 55.0,
            "light_lux": 1200,
            "soil_moisture_pct": 0.0,
            "soil_raw": 26000,
            "water_level_ok": True,
        },
        "device_state_before": {"lamp_on": False, "fan_on": False},
        "decision": {
            "lamp_on": False,
            "fan_on": False,
            "pump_on_seconds": 0.0,
            "notes_for_memory": "test cycle from test_publish",
            "assessment": "Test publish — Wall-e is online and writing to the dashboard.",
        },
        "executed": {"lamp_on": False, "fan_on": False, "pump_seconds": 0.0},
    }

    publish(fake_entry, target)
    print("✅ Published. Check docs/data/latest.json and the dashboard.")


if __name__ == "__main__":
    main()
