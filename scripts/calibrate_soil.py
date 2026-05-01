"""Calibrate the capacitive soil moisture sensor. Records the raw ADC value
when the sensor is dry (in air) and when fully wet (submerged in water), so
the running code can map raw values to a 0-100 % moisture percentage."""

from __future__ import annotations

import statistics
import time

import board
import busio
from adafruit_ads1x15.ads1115 import ADS1115
from adafruit_ads1x15.analog_in import AnalogIn

from src.config import SOIL_ADC_CHANNEL


def sample(channel: AnalogIn, n: int = 50, delay: float = 0.05) -> int:
    samples = []
    for _ in range(n):
        samples.append(channel.value)
        time.sleep(delay)
    return int(statistics.median(samples))


def main() -> None:
    i2c = busio.I2C(board.SCL, board.SDA)
    ads = ADS1115(i2c)
    soil = AnalogIn(ads, SOIL_ADC_CHANNEL)

    print("=== Soil moisture calibration ===")
    print()
    print("Step 1: hold the sensor IN AIR (completely dry).")
    input("Press Enter when ready...")
    dry = sample(soil)
    print(f"  Dry value (median of 50 samples): {dry}")
    print()

    print("Step 2: SUBMERGE the sensor probe in water — at least up to the line.")
    input("Press Enter when ready...")
    wet = sample(soil)
    print(f"  Wet value (median of 50 samples): {wet}")
    print()

    if dry <= wet:
        print("⚠️  Dry value should be HIGHER than wet (capacitive sensors output higher in air).")
        print("    Did you mix up the steps?  Re-run.")
        raise SystemExit(1)

    spread = dry - wet
    print(f"Spread: {spread} (more is better; > 5000 is good)")
    print()
    print("Update src/config.py with these values:")
    print()
    print(f"    SOIL_DRY_RAW = {dry}")
    print(f"    SOIL_WET_RAW = {wet}")


if __name__ == "__main__":
    main()
