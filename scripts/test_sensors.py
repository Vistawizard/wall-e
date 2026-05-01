"""Read every sensor once and print results. Run after wiring is done."""

from __future__ import annotations

from src.sensors import SensorBus


def main() -> None:
    print("Reading sensors (one shot)...")
    bus = SensorBus()
    reading = bus.read()

    print()
    print(f"  air_temp_c       = {reading.air_temp_c}")
    print(f"  humidity_pct     = {reading.humidity_pct}")
    print(f"  light_lux        = {reading.light_lux}")
    print(f"  soil_moisture_pct= {reading.soil_moisture_pct}")
    print(f"  soil_raw         = {reading.soil_raw}")
    print(f"  water_level_ok   = {reading.water_level_ok}")
    print()

    issues = []
    if reading.air_temp_c is None:
        issues.append("DHT22 returned no value (check GPIO4 wiring + 1-wire)")
    if reading.light_lux is None:
        issues.append("BH1750 returned no value (check I2C + address 0x23)")
    if reading.soil_raw is None:
        issues.append("ADS1115 returned no value (check I2C + address 0x48 + soil sensor wiring)")
    if reading.water_level_ok is None:
        issues.append("Float switch read failed (check GPIO5 + GND wiring)")

    if issues:
        print("Issues found:")
        for i in issues:
            print(f"  ⚠️  {i}")
        raise SystemExit(1)

    print("All sensors responded ✅")


if __name__ == "__main__":
    main()
