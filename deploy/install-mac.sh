#!/usr/bin/env bash
# Installs the brain as a launchd agent on macOS. Run on the Mac Studio.
# Requirements first:
#   1. `claude` CLI installed and logged in (`claude /login` once)
#   2. Repo cloned, virtualenv created, requirements-brain.txt installed
#   3. .env filled in with PI_URL, PI_TOKEN, GITHUB_TOKEN, GITHUB_REPO

set -euo pipefail

REPO_DIR="$(cd "$(dirname "$0")/.." && pwd)"
LAUNCHAGENTS="$HOME/Library/LaunchAgents"

if [ ! -f "$REPO_DIR/.env" ]; then
    echo "Missing $REPO_DIR/.env — copy .env.example, fill it in, and re-run."
    exit 1
fi

if [ ! -d "$REPO_DIR/.venv" ]; then
    echo "Missing $REPO_DIR/.venv — create the virtualenv first:"
    echo "    python3 -m venv .venv"
    echo "    .venv/bin/pip install -r requirements-brain.txt"
    exit 1
fi

if ! command -v claude &> /dev/null; then
    echo "Missing 'claude' CLI. Install Claude Code first:"
    echo "    https://docs.claude.com/en/docs/claude-code/quickstart"
    exit 1
fi

mkdir -p "$LAUNCHAGENTS"

install_agent() {
    local name="$1"
    local src="$REPO_DIR/deploy/$name.plist"
    local dst="$LAUNCHAGENTS/$name.plist"
    sed "s|WALLE_REPO|$REPO_DIR|g" "$src" > "$dst"
    launchctl unload "$dst" 2> /dev/null || true
    launchctl load "$dst"
    echo "  ✅ $name"
}

echo "Installing launchd agents..."
install_agent com.walle.brain
install_agent com.walle.watchdog

echo
echo "Wall-e brain + watchdog are running on the Mac."
echo "  status:    launchctl list | grep walle"
echo "  brain log: tail -f $REPO_DIR/data/brain.stdout.log"
echo "  watchdog:  tail -f $REPO_DIR/data/watchdog.stdout.log"
echo "  alerts:    tail -f $REPO_DIR/data/alerts.log"
echo "  test cycle: cd $REPO_DIR && .venv/bin/python -m src.brain --once"
echo "  test ping:  cd $REPO_DIR && .venv/bin/python -m src.watchdog --status"
echo "  stop all:  launchctl unload $LAUNCHAGENTS/com.walle.brain.plist $LAUNCHAGENTS/com.walle.watchdog.plist"
