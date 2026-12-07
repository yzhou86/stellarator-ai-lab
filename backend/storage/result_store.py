from __future__ import annotations

import json

from ..config import RESULT_DIR
from ..schemas.simulation import SimulationResult


def save_full_result(result: SimulationResult) -> None:
    path = RESULT_DIR / f"{result.simulation_id}.json"
    path.write_text(result.model_dump_json(), encoding="utf-8")


def load_full_result(simulation_id: str) -> dict | None:
    path = RESULT_DIR / f"{simulation_id}.json"
    if not path.exists():
        return None
    return json.loads(path.read_text(encoding="utf-8"))
