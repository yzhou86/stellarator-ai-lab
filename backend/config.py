from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")

DATA_DIR = ROOT / "data"
RESULT_DIR = DATA_DIR / "results"
EXPERIMENT_DIR = DATA_DIR / "experiments"
DB_PATH = DATA_DIR / "experiments.db"

MAX_GRID_POINTS = 32_768
MAX_FIELD_LINE_LENGTH = 2_000.0
MAX_COIL_SEGMENTS = 1_200
MAX_COILS = 32
DEFAULT_TIMEOUT_SECONDS = 180.0

for directory in (DATA_DIR, RESULT_DIR, EXPERIMENT_DIR):
    directory.mkdir(parents=True, exist_ok=True)


def llm_config() -> dict[str, str | float | None]:
    """OpenAI-compatible LLM configuration; deterministic planner is used when absent."""
    return {
        "api_key": os.getenv("STELLARATOR_LLM_API_KEY") or os.getenv("OPENAI_API_KEY"),
        "base_url": os.getenv("STELLARATOR_LLM_BASE_URL", "https://api.openai.com/v1"),
        "model": os.getenv("STELLARATOR_LLM_MODEL", "gpt-4o-mini"),
        "timeout": float(os.getenv("STELLARATOR_LLM_TIMEOUT", "20")),
    }
