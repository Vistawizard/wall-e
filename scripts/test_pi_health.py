"""Mac-side script: confirms the Pi HTTP service is reachable and the
shared token works. Run from the Mac after the Pi service is up."""

from __future__ import annotations

import json
import os

import requests

PI_URL = os.environ["PI_URL"].rstrip("/")
PI_TOKEN = os.environ["PI_TOKEN"]


def main() -> None:
    print(f"Pinging {PI_URL}/health (no auth)...")
    r = requests.get(f"{PI_URL}/health", timeout=10)
    r.raise_for_status()
    print(f"  -> {r.json()}")

    print(f"Calling {PI_URL}/state with token...")
    r = requests.get(
        f"{PI_URL}/state",
        headers={"X-Pi-Token": PI_TOKEN},
        timeout=60,
    )
    r.raise_for_status()
    state = r.json()

    # Don't print the base64 image
    snapshot = {k: v for k, v in state.items() if k != "image_b64"}
    print(json.dumps(snapshot, indent=2))
    print(f"  image_b64 length: {len(state['image_b64'])} chars")
    print()
    print("✅ Pi service reachable and authenticated")


if __name__ == "__main__":
    main()
