from __future__ import annotations

import json
from datetime import datetime

from ..schemas.simulation import SimulationResult, SimulationSummary
from .database import _LOCK, connect


def save_experiment(result: SimulationResult) -> None:
    summary = {
        "status": result.status,
        "verification": result.analysis.get("verification", "Unverified"),
        "metrics": result.analysis.get("metrics", {}),
    }
    with _LOCK, connect() as conn:
        conn.execute(
            """
            INSERT OR REPLACE INTO experiments
            (simulation_id, created_at, prompt, status, physics_model, solver,
             parameters, summary, report, result_json)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                result.simulation_id,
                result.created_at.isoformat(),
                result.prompt,
                result.status,
                result.physics_model.get("model_type", "unknown"),
                result.physics_model.get("solver_name", "unknown"),
                json.dumps(result.physics_model.get("parameters", {}), ensure_ascii=False),
                json.dumps(summary, ensure_ascii=False),
                result.report,
                result.model_dump_json(),
            ),
        )


def list_experiments(limit: int = 50) -> list[SimulationSummary]:
    with _LOCK, connect() as conn:
        rows = conn.execute(
            "SELECT * FROM experiments ORDER BY created_at DESC LIMIT ?", (limit,)
        ).fetchall()
    return [
        SimulationSummary(
            simulation_id=row["simulation_id"],
            created_at=row["created_at"],
            prompt=row["prompt"],
            status=row["status"],
            physics_model=row["physics_model"],
            solver=row["solver"],
            summary=json.loads(row["summary"]),
        )
        for row in rows
    ]


def get_experiment(simulation_id: str) -> dict | None:
    with _LOCK, connect() as conn:
        row = conn.execute(
            "SELECT * FROM experiments WHERE simulation_id = ?", (simulation_id,)
        ).fetchone()
    if row is None:
        return None
    return {
        "simulation_id": row["simulation_id"],
        "created_at": row["created_at"],
        "prompt": row["prompt"],
        "status": row["status"],
        "parameters": json.loads(row["parameters"]),
        "summary": json.loads(row["summary"]),
        "report": row["report"],
    }


def experiment_count() -> int:
    with _LOCK, connect() as conn:
        return int(conn.execute("SELECT COUNT(*) FROM experiments").fetchone()[0])


def get_experiment_result(simulation_id: str) -> dict | None:
    with _LOCK, connect() as conn:
        row = conn.execute(
            "SELECT result_json FROM experiments WHERE simulation_id = ?", (simulation_id,)
        ).fetchone()
    if row is None or not row["result_json"]:
        return None
    return json.loads(row["result_json"])


def save_demo_cache(cache_key: str, result: SimulationResult) -> None:
    with _LOCK, connect() as conn:
        conn.execute(
            """
            INSERT OR REPLACE INTO demo_cache (cache_key, simulation_id, result_json, updated_at)
            VALUES (?, ?, ?, ?)
            """,
            (cache_key, result.simulation_id, result.model_dump_json(), datetime.now().isoformat()),
        )


def get_demo_cache(cache_key: str = "demo") -> dict | None:
    with _LOCK, connect() as conn:
        row = conn.execute(
            "SELECT result_json, updated_at FROM demo_cache WHERE cache_key = ?", (cache_key,)
        ).fetchone()
    if row is None:
        return None
    return {
        "result": json.loads(row["result_json"]),
        "updated_at": row["updated_at"],
    }


def clear_demo_cache(cache_key: str = "demo") -> bool:
    with _LOCK, connect() as conn:
        cursor = conn.execute("DELETE FROM demo_cache WHERE cache_key = ?", (cache_key,))
    return cursor.rowcount > 0


def clear_demo_caches(prefix: str = "demo") -> bool:
    with _LOCK, connect() as conn:
        cursor = conn.execute(
            "DELETE FROM demo_cache WHERE cache_key LIKE ?", (f"{prefix}%",)
        )
    return cursor.rowcount > 0
