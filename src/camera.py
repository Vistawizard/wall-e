from __future__ import annotations

import base64
from datetime import datetime
from pathlib import Path

from picamera2 import Picamera2

from .config import IMAGES_DIR


def capture() -> tuple[Path, str]:
    IMAGES_DIR.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%dT%H%M%S")
    path = IMAGES_DIR / f"{timestamp}.jpg"

    cam = Picamera2()
    config = cam.create_still_configuration(main={"size": (1280, 960)})
    cam.configure(config)
    cam.start()
    cam.capture_file(str(path))
    cam.close()

    encoded = base64.b64encode(path.read_bytes()).decode("ascii")
    return path, encoded
