"""HTTP client used by the brain to talk to the Pi. Lives on the Mac side."""

from __future__ import annotations

import base64
import os
from pathlib import Path

import requests

PI_URL = os.environ["PI_URL"].rstrip("/")
PI_TOKEN = os.environ["PI_TOKEN"]

_HEADERS = {"X-Pi-Token": PI_TOKEN}


def fetch_state() -> dict:
    r = requests.get(f"{PI_URL}/state", headers=_HEADERS, timeout=60)
    r.raise_for_status()
    return r.json()


def apply_decision(lamp_on: bool, fan_on: bool, pump_seconds: float) -> dict:
    body = {
        "lamp_on": lamp_on,
        "fan_on": fan_on,
        "pump_seconds": pump_seconds,
    }
    r = requests.post(f"{PI_URL}/actuate", json=body, headers=_HEADERS, timeout=120)
    r.raise_for_status()
    return r.json()


def save_image(state: dict, target: Path) -> Path:
    """Write the base64 image from /state to disk. Returns the path."""
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(base64.b64decode(state["image_b64"]))
    return target
