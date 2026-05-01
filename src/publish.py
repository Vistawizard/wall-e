"""Publishes cycle data and images to the docs/ folder, then commits and pushes
to GitHub. GitHub Pages serves docs/ as the public dashboard."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
from datetime import datetime, timedelta
from pathlib import Path

from .config import ROOT

DOCS_DATA = ROOT / "docs" / "data"
IMAGES_DIR = DOCS_DATA / "images"
RECENT_PATH = DOCS_DATA / "recent.json"
LATEST_PATH = DOCS_DATA / "latest.json"
MANIFEST_PATH = DOCS_DATA / "manifest.json"
POEMS_DIR = DOCS_DATA / "poems"

RECENT_KEEP = 96  # 96 cycles × 30 min = 48h of history
HOURLY_KEEP = 168  # 7 days of hourly snapshots

GITHUB_TOKEN = os.environ.get("GITHUB_TOKEN")
GITHUB_REPO = os.environ.get("GITHUB_REPO")  # e.g. "Vistawizard/wall-e"


def _ensure_dirs() -> None:
    IMAGES_DIR.mkdir(parents=True, exist_ok=True)
    POEMS_DIR.mkdir(parents=True, exist_ok=True)


def _slim_entry(entry: dict) -> dict:
    """Strip large fields (image bytes are stored separately)."""
    slim = dict(entry)
    slim.pop("usage", None)
    return slim


def _update_recent(entry: dict) -> None:
    history: list[dict] = []
    if RECENT_PATH.exists():
        try:
            history = json.loads(RECENT_PATH.read_text())
        except json.JSONDecodeError:
            history = []
    history.append(_slim_entry(entry))
    history = history[-RECENT_KEEP:]
    RECENT_PATH.write_text(json.dumps(history, indent=2))


def _copy_latest_image(source: Path) -> None:
    shutil.copy2(source, IMAGES_DIR / "latest.jpg")


def _maybe_save_hourly(source: Path, started_at: datetime) -> str | None:
    """Save a hourly snapshot if there isn't one for the current hour yet."""
    name = started_at.strftime("%Y%m%dT%H00") + ".jpg"
    target = IMAGES_DIR / name
    if target.exists():
        return None
    shutil.copy2(source, target)
    return name


def _prune_old_hourlies() -> None:
    """Keep only the last HOURLY_KEEP hourly images."""
    hourlies = sorted(IMAGES_DIR.glob("[0-9]" * 8 + "T[0-9][0-9]00.jpg"))
    for old in hourlies[:-HOURLY_KEEP]:
        old.unlink(missing_ok=True)


def _update_manifest() -> None:
    """List images and poems for the dashboard JS to render."""
    images = sorted(p.name for p in IMAGES_DIR.glob("*.jpg") if p.name != "latest.jpg")
    poems = sorted(p.stem for p in POEMS_DIR.glob("*.md"))
    manifest = {
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "images": images,
        "poems": poems,
    }
    MANIFEST_PATH.write_text(json.dumps(manifest, indent=2))


def _git(*args: str) -> None:
    """Run a git command in the repo root. Raises on non-zero exit."""
    subprocess.run(["git", *args], cwd=ROOT, check=True, capture_output=True)


def _git_remote_with_token() -> str | None:
    if not (GITHUB_TOKEN and GITHUB_REPO):
        return None
    return f"https://x-access-token:{GITHUB_TOKEN}@github.com/{GITHUB_REPO}.git"


def _push() -> None:
    """Cycle-time wrapper: push with a "cycle" commit message."""
    push_docs(f"cycle: {datetime.now().isoformat(timespec='seconds')}")


def push_docs(commit_message: str) -> bool:
    """Stage everything under docs/, commit, and push. Returns True if a
    push happened, False if there was nothing to commit. Used by both the
    brain (full cycle) and the watchdog (health-only updates)."""
    if not (GITHUB_TOKEN and GITHUB_REPO):
        return False
    try:
        result = subprocess.run(
            ["git", "status", "--porcelain", "docs/"],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=True,
        )
    except subprocess.CalledProcessError:
        return False

    if not result.stdout.strip():
        return False

    try:
        _git("add", "docs/")
        _git("-c", "user.email=wally@biodome.local", "-c", "user.name=Wall-e",
             "commit", "-m", commit_message)
        remote = _git_remote_with_token()
        if remote:
            _git("push", remote, "HEAD:main")
        return True
    except subprocess.CalledProcessError as e:
        print(f"  ⚠️  push failed: {e.stderr.decode() if e.stderr else e}")
        return False


def publish(entry: dict, image_path: Path) -> None:
    """Write cycle outputs to docs/ and push to GitHub.
    `entry` is the same dict appended to the local JSONL log.
    `image_path` is the captured image for this cycle."""
    _ensure_dirs()
    started_at = datetime.fromisoformat(entry["timestamp"])

    _copy_latest_image(image_path)
    _maybe_save_hourly(image_path, started_at)
    _prune_old_hourlies()

    LATEST_PATH.write_text(json.dumps(_slim_entry(entry), indent=2))
    _update_recent(entry)
    _update_manifest()

    _push()
