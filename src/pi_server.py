"""HTTP service running on the Pi. Exposes sensors + actuators to the brain
(which lives on the user's Mac). Authentication is a shared bearer token
in the X-Pi-Token header."""

from __future__ import annotations

import os
from contextlib import asynccontextmanager
from dataclasses import asdict
from typing import Annotated

from fastapi import Depends, FastAPI, Header, HTTPException
from pydantic import BaseModel, Field

from . import devices
from .camera import capture
from .sensors import SensorBus

PI_TOKEN = os.environ["PI_TOKEN"]

_sensor_bus: SensorBus | None = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    global _sensor_bus
    _sensor_bus = SensorBus()
    yield


app = FastAPI(title="wall-e Pi service", lifespan=lifespan)


def verify(x_pi_token: Annotated[str, Header()]) -> None:
    if x_pi_token != PI_TOKEN:
        raise HTTPException(401, "bad token")


class Actuation(BaseModel):
    lamp_on: bool
    fan_on: bool
    pump_seconds: float = Field(default=0.0, ge=0.0, le=30.0)


@app.get("/health")
def health() -> dict:
    return {"ok": True}


@app.get("/state", dependencies=[Depends(verify)])
def state() -> dict:
    """Read all sensors, capture a fresh image, return everything in one
    call so the brain has a consistent snapshot."""
    assert _sensor_bus is not None
    reading = _sensor_bus.read()
    image_path, image_b64 = capture()
    device_state = devices.get_state()
    return {
        "sensors": reading.as_dict(),
        "device_state": asdict(device_state),
        "image_b64": image_b64,
        "image_filename": image_path.name,
    }


@app.post("/actuate", dependencies=[Depends(verify)])
def actuate(body: Actuation) -> dict:
    """Apply the brain's decision. The Pi enforces water-level safety —
    pump runs only if the float switch reads OK."""
    assert _sensor_bus is not None
    water_ok = _sensor_bus.read().water_level_ok
    executed = devices.apply(
        lamp_on=body.lamp_on,
        fan_on=body.fan_on,
        pump_seconds=body.pump_seconds,
        water_level_ok=water_ok,
    )
    return {"executed": executed, "water_level_ok": water_ok}
