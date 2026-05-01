"""Pulse the water pump for a configurable duration. Submerge the sensor in
test water before running. Defaults to 2 seconds (~50 mL)."""

from __future__ import annotations

import argparse

from src.devices import Pump


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--seconds", type=float, default=2.0)
    args = parser.parse_args()

    seconds = max(0.0, min(args.seconds, 10.0))
    pump = Pump()
    print(f"Running pump for {seconds:.1f} s (~{seconds * 25:.0f} mL)...")
    try:
        pump.run_for(seconds)
        print("Done ✅ — visually confirm water moved through the tubing.")
    finally:
        pump.close()


if __name__ == "__main__":
    main()
