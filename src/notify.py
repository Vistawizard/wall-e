"""Notification helpers shared by watchdog and poet. Each channel is
optional — calls become no-ops when the relevant env var isn't set."""

from __future__ import annotations

import os
import shutil
import subprocess
import sys

import requests

DISCORD_WEBHOOK_URL = os.environ.get("DISCORD_WEBHOOK_URL")

# Discord rejects messages over 2000 chars — leave room for our title.
_DISCORD_MAX = 1900


def macos(title: str, message: str) -> None:
    """Best-effort macOS notification via osascript."""
    if sys.platform != "darwin" or not shutil.which("osascript"):
        return
    safe_title = title.replace('"', '\\"')
    safe_msg = message.replace('"', '\\"')
    try:
        subprocess.run(
            ["osascript", "-e",
             f'display notification "{safe_msg}" with title "{safe_title}"'],
            check=False,
            timeout=5,
        )
    except (subprocess.SubprocessError, OSError):
        pass


def discord(title: str | None, message: str) -> None:
    """Post to the configured Discord webhook. `title` is shown as a bold
    heading; pass None to send the message body only."""
    if not DISCORD_WEBHOOK_URL:
        return
    body = f"**{title}**\n{message}" if title else message
    if len(body) > _DISCORD_MAX:
        body = body[: _DISCORD_MAX - 1] + "…"
    try:
        requests.post(
            DISCORD_WEBHOOK_URL,
            json={"username": "Wall-e", "content": body},
            timeout=10,
        )
    except requests.RequestException as e:
        print(f"  ⚠️  discord notify failed: {e}")


def alert(title: str, message: str) -> None:
    """Multi-channel alert: macOS + Discord. Used for outages and recoveries."""
    macos(title, message)
    discord(title, message)
