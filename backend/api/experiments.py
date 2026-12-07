from __future__ import annotations

from fastapi import APIRouter, HTTPException

from ..storage import experiment_repository
from ..storage.result_store import load_full_result

router = APIRouter(prefix="/api", tags=["experiments"])


@router.get("/experiments")
async def list_experiments(limit: int = 50) -> dict:
    experiments = experiment_repository.list_experiments(limit)
    return {"total": experiment_repository.experiment_count(), "experiments": [e.model_dump(mode="json") for e in experiments]}


@router.get("/experiments/{simulation_id}")
async def get_experiment(simulation_id: str) -> dict:
    experiment = experiment_repository.get_experiment(simulation_id)
    if experiment is None:
        raise HTTPException(status_code=404, detail="Experiment not found")
    return experiment


@router.get("/results/{simulation_id}")
async def get_result(simulation_id: str) -> dict:
    result = load_full_result(simulation_id)
    if result is None:
        raise HTTPException(status_code=404, detail="Simulation result not found")
    return result
