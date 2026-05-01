"""Toggle the Tapo P100 smart plug. Run once after pairing the plug in the
Tapo app and adding TAPO_LAMP_IP / TAPO_EMAIL / TAPO_PASSWORD to .env."""

from __future__ import annotations

import asyncio
import time

from src.devices import LampController


async def main() -> None:
    lamp = LampController()
    initial = await lamp.status()
    print(f"Initial state: {'on' if initial else 'off'}")

    print("Setting ON...")
    await lamp.set(True)
    time.sleep(2)
    after_on = await lamp.status()
    print(f"  -> {'on ✅' if after_on else 'still off ❌'}")

    print("Setting OFF...")
    await lamp.set(False)
    time.sleep(2)
    after_off = await lamp.status()
    print(f"  -> {'off ✅' if not after_off else 'still on ❌'}")

    if not (after_on and not after_off):
        raise SystemExit(1)
    print("Tapo control verified ✅")


if __name__ == "__main__":
    asyncio.run(main())
