from __future__ import annotations

from pathlib import Path
from typing import Any

import numpy as np

from ..config import RESULT_DIR


def save_arrays(simulation_id: str, arrays: dict[str, Any]) -> str | None:
    arrays = {k: np.asarray(v) for k, v in arrays.items() if v is not None}
    if not arrays:
        return None
    path = RESULT_DIR / f"{simulation_id}.npz"
    np.savez_compressed(path, **arrays)
    return str(path)


def load_arrays(simulation_id: str) -> dict[str, np.ndarray] | None:
    path: Path = RESULT_DIR / f"{simulation_id}.npz"
    if not path.exists():
        return None
    with np.load(path, allow_pickle=False) as data:
        return {key: data[key] for key in data.files}
