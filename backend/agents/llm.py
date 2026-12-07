"""OpenAI-compatible LLM access (Alibaba Qwen / DashScope supported).

The LLM may parse intent and polish prose only. It never computes, invents or
modifies physical values; all numbers shown to users come from Physics Tools.
"""

from __future__ import annotations

import json
import ssl
import urllib.error
import urllib.request

import certifi

from ..config import llm_config


def available() -> bool:
    config = llm_config()
    return bool(config["api_key"])


def model_name() -> str:
    return str(llm_config()["model"])


def _chat(messages: list[dict], temperature: float = 0.2) -> str | None:
    config = llm_config()
    if not config["api_key"]:
        return None
    body = json.dumps(
        {
            "model": config["model"],
            "temperature": temperature,
            "messages": messages,
        }
    ).encode("utf-8")
    request = urllib.request.Request(
        f"{str(config['base_url']).rstrip('/')}/chat/completions",
        data=body,
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {config['api_key']}",
        },
    )
    try:
        context = ssl.create_default_context(cafile=certifi.where())
        with urllib.request.urlopen(
            request, timeout=float(config["timeout"]), context=context
        ) as response:
            payload = json.loads(response.read().decode("utf-8"))
        content = payload["choices"][0]["message"]["content"]
        return str(content).strip() if content is not None else None
    except (
        urllib.error.URLError,
        urllib.error.HTTPError,
        KeyError,
        IndexError,
        ValueError,
        TimeoutError,
        OSError,
    ):
        return None


def structured_intent(user_prompt: str, allowed_tasks: list[str]) -> dict | None:
    """Ask the LLM to classify tasks and extract explicit numeric parameters."""
    system = (
        "You are a physics simulation intent parser. Output ONLY a JSON object, no markdown, "
        "no explanation. Fields: tasks (array of task names chosen from the allowed list); "
        "major_radius, minor_radius, field_periods, coil_count (use null when the user did not "
        "state the value). Do not guess or invent numeric values. Allowed tasks: "
        + ", ".join(allowed_tasks)
    )
    content = _chat(
        [
            {"role": "system", "content": system},
            {"role": "user", "content": user_prompt[:3000]},
        ],
        temperature=0.0,
    )
    if not content:
        return None
    start, end = content.find("{"), content.rfind("}")
    if start < 0 or end <= start:
        return None
    try:
        parsed = json.loads(content[start : end + 1])
    except json.JSONDecodeError:
        return None
    return parsed if isinstance(parsed, dict) else None


def polish_explanation(facts: dict, system_prompt: str, user_prompt: str) -> str | None:
    """Ask the LLM to rewrite prose using only the supplied computed facts."""
    return _chat(
        [
            {"role": "system", "content": system_prompt},
            {
                "role": "user",
                "content": (
                    f"User request: {user_prompt}\n\n"
                    "Computed facts (JSON). You may only use these numbers, never invent new ones:\n"
                    + json.dumps(facts, ensure_ascii=False)
                ),
            },
        ]
    )
