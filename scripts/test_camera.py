"""Capture one frame from the Pi camera and save it under data/images/."""

from __future__ import annotations

from src.camera import capture


def main() -> None:
    print("Capturing one frame...")
    path, b64 = capture()
    print(f"Saved: {path}")
    print(f"Encoded length: {len(b64)} chars (~{len(b64) * 3 // 4} bytes binary)")
    print("✅ Open the file to confirm the plant is in frame and exposure is OK.")


if __name__ == "__main__":
    main()
