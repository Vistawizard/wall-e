from __future__ import annotations

import asyncio
import time
from dataclasses import dataclass

from gpiozero import OutputDevice
from kasa import SmartPlug

from .config import (
    FAN_GPIO_PIN,
    PUMP_GPIO_PIN,
    TAPO_EMAIL,
    TAPO_LAMP_IP,
    TAPO_PASSWORD,
)


@dataclass
class DeviceState:
    lamp_on: bool
    fan_on: bool


class LampController:
    def __init__(self) -> None:
        if not TAPO_LAMP_IP:
            raise RuntimeError("TAPO_LAMP_IP not set in .env")
        self._plug = SmartPlug(
            TAPO_LAMP_IP,
            credentials=_credentials(),
        )

    async def status(self) -> bool:
        await self._plug.update()
        return bool(self._plug.is_on)

    async def set(self, on: bool) -> None:
        await self._plug.update()
        if on and not self._plug.is_on:
            await self._plug.turn_on()
        elif not on and self._plug.is_on:
            await self._plug.turn_off()


class Pump:
    """Drives a relay channel. The 333022 4-ch relay triggers on logic HIGH
    (>3.3V) — default `active_high=True` works directly."""

    def __init__(self) -> None:
        self._relay = OutputDevice(PUMP_GPIO_PIN, initial_value=False)

    def run_for(self, seconds: float) -> None:
        if seconds <= 0:
            return
        seconds = min(seconds, 30.0)  # safety cap: never run more than 30s
        self._relay.on()
        try:
            time.sleep(seconds)
        finally:
            self._relay.off()

    def close(self) -> None:
        self._relay.close()


class Fan:
    """Air circulation + pollination vibration during flowering."""

    def __init__(self) -> None:
        self._relay = OutputDevice(FAN_GPIO_PIN, initial_value=False)

    def status(self) -> bool:
        return bool(self._relay.value)

    def set(self, on: bool) -> None:
        if on:
            self._relay.on()
        else:
            self._relay.off()

    def close(self) -> None:
        self._relay.close()


def _credentials():
    if TAPO_EMAIL and TAPO_PASSWORD:
        from kasa import Credentials

        return Credentials(TAPO_EMAIL, TAPO_PASSWORD)
    return None


def get_state() -> DeviceState:
    lamp = LampController()
    fan = Fan()
    try:
        return DeviceState(
            lamp_on=asyncio.run(lamp.status()),
            fan_on=fan.status(),
        )
    finally:
        fan.close()


def apply(
    lamp_on: bool,
    fan_on: bool,
    pump_seconds: float = 0.0,
    water_level_ok: bool | None = True,
) -> dict:
    """Apply Claude's decisions. Returns a dict of actually-executed actions
    (e.g. pump_seconds may be clamped to 0 if reservoir is dry)."""
    executed: dict[str, object] = {}

    lamp = LampController()
    asyncio.run(lamp.set(lamp_on))
    executed["lamp_on"] = lamp_on

    fan = Fan()
    try:
        fan.set(fan_on)
        executed["fan_on"] = fan_on
    finally:
        fan.close()

    # Safety: never run pump dry. If float switch reads low or unknown, skip.
    if pump_seconds > 0 and water_level_ok is True:
        pump = Pump()
        try:
            pump.run_for(pump_seconds)
            executed["pump_seconds"] = pump_seconds
        finally:
            pump.close()
    else:
        executed["pump_seconds"] = 0.0
        if pump_seconds > 0:
            executed["pump_skipped_reason"] = (
                "water_level_low" if water_level_ok is False else "water_level_unknown"
            )

    return executed
