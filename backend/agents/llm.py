"""Optional OpenAI-compatible LLM access. Never used to compute physics values."""

from __future__ import annotations

import json
import urllib.error
import urllib.request

from ..config import llm_config


def available() -> bool:
    config = llm_config()
    return bool(config["api_key"])


def polish_explanation(facts: dict, system_prompt: str, user_prompt: str) -> str | None:
    """Ask an LLM to rewrite prose only; return None when unavailable or on error."""
    config = llm_config()
    if not config["api_key"]:
        return None
    body = json.dumps(
        {
            "model": config["model"],
            "temperature": 0.2,
            "messages": [
                {"role": "system", "content": system_prompt},
                {
                    "role": "user",
                    "content": (
                        f"User request: {user_prompt}\n\n"
                        "Computed facts (JSON). You may only use these numbers, never invent new ones:\n"
                        + json.dumps(facts, ensure_ascii=False)
                    ),
                },
            ],
        }
    ).encode("utf-8")
    request = urllib.request.Request(
        f"{config['base_url'].rstrip('/')}/chat/completions",
        data=body,
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {config['api_key']}",
        },
    )
    try:
        with urllib.request.urlopen(request, timeout=float(config["timeout"])) as response:
            payload = json.loads(response.read().decode("utf-8"))
        return payload["choices"][0]["message"]["content"].strip()
    except (urllib.error.URLError, KeyError, IndexError, ValueError, TimeoutError):
        return None
