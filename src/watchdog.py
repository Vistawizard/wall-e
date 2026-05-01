"""Health monitor. Runs every 5 minutes via launchd. Detects two failure
modes and tries to auto-recover from the simpler one before alerting.

Failure modes:
  1. Pi unreachable (HTTP /health fails) — caused by power, Wi-Fi, or
     a crashed walle-pi service. Try `ssh sudo systemctl restart` first;
     alert only if recovery fails.
  2. Brain stale (no cycle in >60 min) — brain crashed, Claude Code is
     wedged, or git push is failing. No auto-recovery — needs human eyes.

Notification channels (all optional, fire in parallel):
  - macOS notification (when running on the Mac)
  - Discord webhook (if DISCORD_WEBHOOK_URL is set)
  - data/alerts.log (always)
  - docs/data/health.json (always — drives the dashboard banner)
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import time
from datetime import datetime, timedelta, timezone
from typing import Optional

import requests

from . import notify as notify_mod
from .config import DATA_DIR, LOG_PATH, ROOT

PI_URL = os.environ["PI_URL"].rstrip("/")
PI_SSH_HOST = os.environ.get("PI_SSH_HOST", "")  # e.g. walle@walle.local
AUTO_RESTART_ENABLED = os.environ.get("AUTO_RESTART_ENABLED", "true").lower() in ("1", "true", "yes")

STATE_PATH = DATA_DIR / "watchdog.json"
ALERTS_LOG = DATA_DIR / "alerts.log"
HEALTH_PATH = ROOT / "docs" / "data" / "health.json"

PING_TIMEOUT = 10
ALERT_AFTER_FAILURES = 3                        # ~15 min at 5 min interval
RE_ALERT_AFTER = timedelta(hours=1)             # don't re-alert for the same Pi outage
STALE_CYCLE_THRESHOLD = timedelta(minutes=60)   # one missed cycle
RE_ALERT_BRAIN_AFTER = timedelta(hours=4)       # less spammy than Pi alert
RECOVERY_PAUSE_SECONDS = 15                     # wait between SSH restart and re-ping


def now() -> datetime:
    return datetime.now(timezone.utc)


def parse_iso(value: Optional[str]) -> Optional[datetime]:
    if not value:
        return None
    try:
        return datetime.fromisoformat(value)
    except ValueError:
        return None


# ─────────────────────────── Health checks ───────────────────────────


def ping() -> bool:
    try:
        r = requests.get(f"{PI_URL}/health", timeout=PING_TIMEOUT)
        return r.status_code == 200 and r.json().get("ok") is True
    except (requests.RequestException, ValueError):
        return False


def last_cycle_at() -> Optional[datetime]:
    """Read the timestamp of the most recent log entry. Returns None if
    the log is missing or empty (pre-first-cycle)."""
    if not LOG_PATH.exists():
        return None
    try:
        with LOG_PATH.open("rb") as f:
            f.seek(0, 2)
            size = f.tell()
            chunk = f.read() if size < 8192 else (f.seek(-8192, 2), f.read())[1]
        last_line = chunk.decode("utf-8", errors="ignore").strip().splitlines()[-1]
        entry = json.loads(last_line)
    except (OSError, ValueError, IndexError):
        return None

    ts = parse_iso(entry.get("timestamp"))
    if ts and ts.tzinfo is None:
        # log timestamps are naive local; assume system tz, normalize to UTC
        ts = ts.astimezone(timezone.utc)
    return ts


# ─────────────────────────── Auto-recovery ───────────────────────────


def attempt_pi_restart() -> bool:
    """Try to restart walle-pi.service via SSH. Returns True on a
    successful restart command (not necessarily a service recovery)."""
    if not (AUTO_RESTART_ENABLED and PI_SSH_HOST):
        return False
    try:
        result = subprocess.run(
            [
                "ssh",
                "-o", "BatchMode=yes",         # never prompt for password
                "-o", "ConnectTimeout=10",
                "-o", "StrictHostKeyChecking=accept-new",
                PI_SSH_HOST,
                "sudo systemctl restart walle-pi",
            ],
            capture_output=True,
            text=True,
            timeout=30,
        )
        if result.returncode == 0:
            print("  🔧 ssh restart issued")
            return True
        print(f"  ⚠️  ssh restart failed: {result.stderr.strip()}")
        return False
    except (subprocess.TimeoutExpired, OSError) as e:
        print(f"  ⚠️  ssh restart errored: {e}")
        return False


# ─────────────────────────── Notifications ───────────────────────────


def append_alert(message: str) -> None:
    ALERTS_LOG.parent.mkdir(parents=True, exist_ok=True)
    with ALERTS_LOG.open("a") as f:
        f.write(f"{now().isoformat()}  {message}\n")


def notify(title: str, message: str, category: str) -> None:
    """Fire all notification channels. `category` goes into the alerts log."""
    append_alert(f"{category:<10} {message}")
    notify_mod.alert(title, message)


# ─────────────────────────── State ───────────────────────────


def _empty_state() -> dict:
    return {
        "last_check_at": None,
        "last_ok_at": None,
        "consecutive_failures": 0,
        "last_alerted_at": None,
        "currently_offline": False,
        "restart_attempted_at": None,
        "brain_stale": False,
        "brain_alerted_at": None,
    }


def load_state() -> dict:
    if not STATE_PATH.exists():
        return _empty_state()
    try:
        state = json.loads(STATE_PATH.read_text())
    except json.JSONDecodeError:
        return _empty_state()
    # Backfill any missing keys from upgrades
    for key, default in _empty_state().items():
        state.setdefault(key, default)
    return state


def save_state(state: dict) -> None:
    STATE_PATH.parent.mkdir(parents=True, exist_ok=True)
    STATE_PATH.write_text(json.dumps(state, indent=2))


def write_health(state: dict) -> None:
    HEALTH_PATH.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "status": "offline" if state.get("currently_offline") else "ok",
        "last_ok_at": state.get("last_ok_at"),
        "last_check_at": state.get("last_check_at"),
        "consecutive_failures": state.get("consecutive_failures", 0),
        "brain_stale": state.get("brain_stale", False),
    }
    HEALTH_PATH.write_text(json.dumps(payload, indent=2))


def push_health_change() -> None:
    """Push docs/ so the public dashboard reflects offline state during an
    outage (the brain itself can't push when the Pi is unreachable)."""
    try:
        from .publish import push_docs

        push_docs(f"health: {now().isoformat()}")
    except Exception as e:
        print(f"  ⚠️  health push failed: {e}")


# ─────────────────────────── Main check ───────────────────────────


def should_re_alert(last_iso: Optional[str], cooldown: timedelta) -> bool:
    last = parse_iso(last_iso)
    if not last:
        return True
    return now() - last >= cooldown


def check_pi(state: dict) -> bool:
    """Returns True if the Pi is OK at end-of-check (after possible
    auto-restart). Updates state in place."""
    state["last_check_at"] = now().isoformat()
    was_offline = state.get("currently_offline", False)

    ok = ping()
    print(f"  Pi /health -> {'OK' if ok else 'FAIL'}")

    if ok:
        state["last_ok_at"] = state["last_check_at"]
        state["consecutive_failures"] = 0
        state["currently_offline"] = False
        if was_offline:
            msg = "Wall-e Pi is back online."
            print(f"  ✅ {msg}")
            notify("Wall-e — recovered", msg, "RECOVERED")
            state["last_alerted_at"] = None
            state["restart_attempted_at"] = None
        return True

    state["consecutive_failures"] += 1
    failures = state["consecutive_failures"]
    print(f"  consecutive failures: {failures} (~{failures * 5} min)")

    if failures < ALERT_AFTER_FAILURES:
        return False

    # Threshold reached. Try auto-recovery once per outage before alerting.
    if not state.get("restart_attempted_at"):
        if attempt_pi_restart():
            state["restart_attempted_at"] = now().isoformat()
            print(f"  …waiting {RECOVERY_PAUSE_SECONDS}s for service to come back")
            time.sleep(RECOVERY_PAUSE_SECONDS)
            if ping():
                msg = "Wall-e Pi auto-recovered via systemctl restart."
                print(f"  ✅ {msg}")
                notify("Wall-e — auto-recovered", msg, "AUTOFIX")
                state["last_ok_at"] = now().isoformat()
                state["consecutive_failures"] = 0
                state["currently_offline"] = False
                state["last_alerted_at"] = None
                state["restart_attempted_at"] = None
                return True

    # Auto-recovery either disabled, didn't fire, or didn't work. Alert.
    state["currently_offline"] = True
    if should_re_alert(state.get("last_alerted_at"), RE_ALERT_AFTER):
        msg = f"Wall-e Pi has been offline for ~{failures * 5} min."
        print(f"  🚨 {msg}")
        notify("Wall-e — Pi offline", msg, "OFFLINE")
        state["last_alerted_at"] = now().isoformat()
    return False


def check_brain(state: dict) -> None:
    """Stale-cycle detector. The brain runs every 30 min on launchd; if
    no cycle has appeared in 60 min, something on the Mac side is broken."""
    last = last_cycle_at()
    if last is None:
        # No cycles ever — pre-first-cycle, nothing to alert about
        state["brain_stale"] = False
        state["brain_alerted_at"] = None
        return

    age = now() - last
    if age < STALE_CYCLE_THRESHOLD:
        if state.get("brain_stale"):
            msg = "Wall-e brain resumed cycling."
            print(f"  ✅ {msg}")
            notify("Wall-e — brain recovered", msg, "RECOVERED")
            state["brain_alerted_at"] = None
        state["brain_stale"] = False
        return

    state["brain_stale"] = True
    age_min = int(age.total_seconds() // 60)
    print(f"  ⚠️  brain stale: last cycle {age_min} min ago")
    if should_re_alert(state.get("brain_alerted_at"), RE_ALERT_BRAIN_AFTER):
        msg = (
            f"Wall-e brain hasn't completed a cycle in {age_min} min. "
            f"Check `tail data/brain.stderr.log` and `launchctl list | grep walle`."
        )
        print(f"  🚨 {msg}")
        notify("Wall-e — brain stale", msg, "STALE")
        state["brain_alerted_at"] = now().isoformat()


def run_check() -> int:
    state = load_state()
    pi_was_offline = state.get("currently_offline", False)
    brain_was_stale = state.get("brain_stale", False)

    print(f"[{now().isoformat()}] watchdog check")
    pi_ok = check_pi(state)
    check_brain(state)

    save_state(state)
    write_health(state)

    # Push docs/ if any visible state changed (so the public banner updates
    # even when the brain itself can't push).
    if (state.get("currently_offline") != pi_was_offline
            or state.get("brain_stale") != brain_was_stale):
        push_health_change()

    return 0 if pi_ok else 1


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--status", action="store_true",
                        help="Print current watchdog state and exit")
    parser.add_argument("--test-discord", action="store_true",
                        help="Send a test message to the Discord webhook and exit")
    args = parser.parse_args()

    if args.status:
        print(json.dumps(load_state(), indent=2))
        return

    if args.test_discord:
        if not notify_mod.DISCORD_WEBHOOK_URL:
            print("DISCORD_WEBHOOK_URL not set in .env")
            raise SystemExit(1)
        notify_mod.discord("Wall-e — test", "If you see this, the webhook works.")
        print("Sent.")
        return

    raise SystemExit(run_check())


if __name__ == "__main__":
    main()
