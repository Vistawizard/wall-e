"""Config — split into "Pi-side" and "Brain-side" so each machine only
needs the env vars it actually uses. Importing this module on the Pi with
no PI_TOKEN set will raise; the brain side raises on missing PI_URL etc.
That's deliberate — fail loudly."""

from __future__ import annotations

import os
from datetime import date
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
IMAGES_DIR = DATA_DIR / "images"
LOG_PATH = DATA_DIR / "log.jsonl"
MEMORY_PATH = DATA_DIR / "memory_summary.md"
SYSTEM_PROMPT_PATH = ROOT / "prompts" / "system.md"

PLANTING_DATE = date.fromisoformat(
    os.environ.get("PLANTING_DATE", date.today().isoformat())
)

# ──────────────────────── Pi-side ────────────────────────
# Read by src/pi_server.py and src/sensors.py / src/devices.py.

DHT_GPIO_PIN = 4
PUMP_GPIO_PIN = 17
FAN_GPIO_PIN = 27
WATER_LEVEL_GPIO_PIN = 5
SOIL_ADC_CHANNEL = 0
SOIL_DRY_RAW = 26000
SOIL_WET_RAW = 11000
PUMP_FLOW_ML_PER_SEC = 25  # FIT0910 at 5V

# Tapo plug control happens on the Pi (it's on the same Wi-Fi as the lamp).
TAPO_EMAIL = os.environ.get("TAPO_EMAIL")
TAPO_PASSWORD = os.environ.get("TAPO_PASSWORD")
TAPO_LAMP_IP = os.environ.get("TAPO_LAMP_IP")

# ──────────────────────── Brain-side ─────────────────────
# Read by src/brain.py and src/pi_client.py.

PI_URL = os.environ.get("PI_URL")  # e.g. http://walle.local:8080
PI_TOKEN = os.environ.get("PI_TOKEN")  # shared secret with the Pi

BRAIN_INTERVAL_SECONDS = 30 * 60
SUMMARIZE_EVERY_N_CYCLES = 6

# Optional model override for `claude -p`. Leave unset to use Claude Code's default.
MODEL = os.environ.get("CLAUDE_MODEL")  # e.g. "claude-opus-4-7"

# GitHub publish — read by src/publish.py
GITHUB_TOKEN = os.environ.get("GITHUB_TOKEN")
GITHUB_REPO = os.environ.get("GITHUB_REPO")
