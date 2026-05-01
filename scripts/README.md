# Wall-e bring-up scripts

Each script declares which machine it runs on. Don't run a Pi-side script
on the Mac (or vice versa) — they'll fail on missing imports.

## On the Pi

| Script | Purpose |
|---|---|
| `test_sensors.py` | Read every sensor once, print values, surface wiring issues |
| `test_pump.py --seconds N` | Pulse the pump for N seconds (default 2) |
| `test_fan.py` | Spin the fan for 5 seconds |
| `test_camera.py` | Capture one frame, save under `data/images/` |
| `test_tapo.py` | Toggle the smart plug on then off, verify state |
| `calibrate_soil.py` | Record dry+wet ADC values for soil sensor calibration |

Run with `python -m scripts.test_<name>` from the repo root with the
Pi-side virtualenv activated.

## On the Mac

| Script | Purpose |
|---|---|
| `test_claude.py` | Verify Claude Code CLI works (no API key) |
| `test_pi_health.py` | Confirm Pi HTTP service reachable + token works |
| `test_publish.py` | Push a fake cycle to docs/ + git, verify dashboard updates |
| `python -m src.watchdog --status` | Print current watchdog state (last ping, consecutive failures) |
| `python -m src.watchdog` | Run a single watchdog check now (also runs every 5 min via launchd) |

Run with `python -m scripts.test_<name>` from the repo root with the
brain-side virtualenv activated and `.env` filled in.

## Bring-up order

1. **Pi**: `i2cdetect -y 1` (system tool) → `test_sensors` → `test_camera` →
   `test_pump` → `test_fan` → `test_tapo` → `calibrate_soil` → install
   `walle-pi.service`.
2. **Mac**: `test_claude` → `test_pi_health` → `test_publish` → run
   `python -m src.brain --once` for a real end-to-end cycle → install
   `com.walle.brain.plist`.
