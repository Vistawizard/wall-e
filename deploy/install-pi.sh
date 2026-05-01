#!/usr/bin/env bash
# Installs the Pi HTTP service as a systemd unit. Run on the Pi after:
#   1. Cloning the repo
#   2. Creating .venv and installing requirements-pi.txt
#   3. Filling in .env with PI_TOKEN + Tapo creds

set -euo pipefail

REPO_DIR="$(cd "$(dirname "$0")/.." && pwd)"
SERVICE_FILE="/etc/systemd/system/walle-pi.service"

if [ "$(id -u)" -ne 0 ]; then
    echo "Run as root: sudo $0"
    exit 1
fi

if [ ! -f "$REPO_DIR/.env" ]; then
    echo "Missing $REPO_DIR/.env — copy .env.example, fill it in, and re-run."
    exit 1
fi

if [ ! -d "$REPO_DIR/.venv" ]; then
    echo "Missing $REPO_DIR/.venv — create the virtualenv first:"
    echo "    python3 -m venv --system-site-packages .venv"
    echo "    .venv/bin/pip install -r requirements-pi.txt"
    exit 1
fi

OWNER="$(stat -c '%U' "$REPO_DIR")"
echo "Installing service to $SERVICE_FILE (running as user: $OWNER)..."
sed "s|/home/walle/wall-e|$REPO_DIR|g; s|^User=walle|User=$OWNER|" \
    "$REPO_DIR/deploy/walle-pi.service" > "$SERVICE_FILE"

systemctl daemon-reload
systemctl enable walle-pi.service
systemctl restart walle-pi.service

echo
echo "Pi service running on port 8080."
echo "  status: sudo systemctl status walle-pi"
echo "  logs:   journalctl -u walle-pi -f"
echo "  test:   curl http://localhost:8080/health"
