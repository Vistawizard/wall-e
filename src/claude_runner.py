"""Wraps the Claude Code CLI in non-interactive mode. Uses your local
Claude Code subscription auth — no Anthropic API key required.

The brain shells out to `claude -p`, passes the system prompt + user
message, and lets Claude Code read the plant image off disk via the
Read tool. Output is the raw text from the model — we expect a single
JSON object matching the Decision schema."""

from __future__ import annotations

import json
import re
import subprocess
from pathlib import Path

from .config import SYSTEM_PROMPT_PATH

_TIMEOUT_SECONDS = 5 * 60


class ClaudeRunnerError(RuntimeError):
    pass


def reason(user_message: str, image_path: Path, model: str | None = None) -> str:
    """Run Claude Code once with the cycle prompt, return the raw text reply.
    The plant image is referenced by absolute path — Claude Code uses its
    Read tool to load it (`Read` is in --allowed-tools below)."""
    system_prompt = SYSTEM_PROMPT_PATH.read_text()

    full_user_message = (
        f"{user_message}\n\n"
        f"Plant photo (read this image with the Read tool): {image_path}\n"
    )

    cmd = [
        "claude", "-p", full_user_message,
        "--append-system-prompt", system_prompt,
        "--allowed-tools", "Read",
        "--output-format", "text",
    ]
    if model:
        cmd += ["--model", model]

    result = subprocess.run(
        cmd,
        capture_output=True,
        text=True,
        timeout=_TIMEOUT_SECONDS,
    )

    if result.returncode != 0:
        raise ClaudeRunnerError(
            f"claude -p exited {result.returncode}: {result.stderr.strip()}"
        )

    return result.stdout.strip()


_JSON_BLOCK = re.compile(r"\{[\s\S]*\}", re.MULTILINE)


def extract_json(text: str) -> dict:
    """Pull the first JSON object out of Claude's text response. Tolerates
    leading prose or a markdown code fence."""
    # Strip ```json ... ``` fences if present
    text = re.sub(r"^```(?:json)?\s*", "", text.strip())
    text = re.sub(r"\s*```$", "", text)

    match = _JSON_BLOCK.search(text)
    if not match:
        raise ClaudeRunnerError(f"no JSON object found in claude output: {text[:200]!r}")
    try:
        return json.loads(match.group(0))
    except json.JSONDecodeError as e:
        raise ClaudeRunnerError(f"invalid JSON from claude: {e}\n{match.group(0)[:200]}")
