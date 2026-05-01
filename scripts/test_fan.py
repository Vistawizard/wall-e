"""Toggle the fan on for 5 seconds, then off."""

from __future__ import annotations

import time

from src.devices import Fan


def main() -> None:
    fan = Fan()
    try:
        print("Fan ON...")
        fan.set(True)
        time.sleep(5)
        print("Fan OFF.")
        fan.set(False)
        print("✅ Confirm the blades spun up and the relay clicked twice.")
    finally:
        fan.close()


if __name__ == "__main__":
    main()
