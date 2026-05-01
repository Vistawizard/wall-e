from __future__ import annotations

from dataclasses import dataclass, asdict

import adafruit_bh1750
import adafruit_dht
import board
import busio
from adafruit_ads1x15.ads1115 import ADS1115
from adafruit_ads1x15.analog_in import AnalogIn
from gpiozero import Button

from .config import (
    DHT_GPIO_PIN,
    SOIL_ADC_CHANNEL,
    SOIL_DRY_RAW,
    SOIL_WET_RAW,
    WATER_LEVEL_GPIO_PIN,
)


@dataclass
class Reading:
    air_temp_c: float | None
    humidity_pct: float | None
    light_lux: float | None
    soil_moisture_pct: float | None
    soil_raw: int | None
    water_level_ok: bool | None

    def as_dict(self) -> dict:
        return asdict(self)


class SensorBus:
    def __init__(self) -> None:
        i2c = busio.I2C(board.SCL, board.SDA)
        self._light = adafruit_bh1750.BH1750(i2c)
        self._ads = ADS1115(i2c)
        self._soil = AnalogIn(self._ads, SOIL_ADC_CHANNEL)
        pin = getattr(board, f"D{DHT_GPIO_PIN}")
        self._dht = adafruit_dht.DHT22(pin, use_pulseio=False)
        # Float switch: NO contact closed when water HIGH. pull_up=True makes
        # is_pressed True when the switch closes the line to GND.
        self._water_level = Button(WATER_LEVEL_GPIO_PIN, pull_up=True)

    def read(self) -> Reading:
        try:
            temp = self._dht.temperature
            humidity = self._dht.humidity
        except RuntimeError:
            temp, humidity = None, None

        try:
            lux = self._light.lux
        except OSError:
            lux = None

        try:
            soil_raw = self._soil.value
            soil_pct = _normalize_soil(soil_raw)
        except OSError:
            soil_raw, soil_pct = None, None

        try:
            water_ok = self._water_level.is_pressed
        except Exception:
            water_ok = None

        return Reading(
            air_temp_c=_round(temp, 1),
            humidity_pct=_round(humidity, 1),
            light_lux=_round(lux, 1),
            soil_moisture_pct=_round(soil_pct, 1),
            soil_raw=soil_raw,
            water_level_ok=water_ok,
        )


def _normalize_soil(raw: int) -> float:
    span = SOIL_DRY_RAW - SOIL_WET_RAW
    pct = (SOIL_DRY_RAW - raw) / span * 100
    return max(0.0, min(100.0, pct))


def _round(value: float | None, ndigits: int) -> float | None:
    return None if value is None else round(value, ndigits)
