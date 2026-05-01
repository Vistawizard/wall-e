"""Verify the Claude Code CLI works in non-interactive mode. Run on the
Mac (the brain side). No API key needed — uses your subscription."""

from __future__ import annotations

import subprocess


def main() -> None:
    print("Running: claude -p 'Reply with exactly OK and nothing else.' --output-format text")
    result = subprocess.run(
        [
            "claude", "-p", "Reply with exactly the word OK and nothing else.",
            "--output-format", "text",
        ],
        capture_output=True,
        text=True,
        timeout=60,
    )

    if result.returncode != 0:
        print(f"❌ exited {result.returncode}")
        print(f"   stderr: {result.stderr.strip()}")
        raise SystemExit(1)

    out = result.stdout.strip()
    print(f"Claude returned: {out!r}")

    if "OK" in out.upper():
        print("✅ Claude Code is working with subscription auth")
    else:
        print("⚠️  Unexpected response — check `claude /login` status")
        raise SystemExit(1)


if __name__ == "__main__":
    main()
