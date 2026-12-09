from __future__ import annotations

from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field

from .physics import (
    BayesianDesignParams,
    EquilibriumParams,
    FieldGridParams,
    OptimizationParams,
    PoincareParams,
    RLDesignParams,
    StellaratorModelParams,
    TraceParams,
)
from .tool import ToolCallRecord


class SimulationRequest(BaseModel):
    prompt: str = Field("", max_length=4000)
    model_params: StellaratorModelParams = Field(default_factory=StellaratorModelParams)
    grid_params: FieldGridParams = Field(default_factory=FieldGridParams)
    trace_params: TraceParams | None = None
    poincare_params: PoincareParams | None = None
    equilibrium_params: EquilibriumParams | None = None
    optimization_params: OptimizationParams | None = None
    bayesian_params: BayesianDesignParams | None = None
    rl_params: RLDesignParams | None = None
    tasks: list[str] | None = Field(None, max_length=12)
    cache_key: str | None = Field(None, max_length=32, pattern="^[a-z0-9_-]+$")


class ProgressLog(BaseModel):
    timestamp: datetime
    stage: str
    message: str
    level: str = "info"


class SimulationResult(BaseModel):
    simulation_id: str
    status: str
    created_at: datetime
    prompt: str
    intent: dict = Field(default_factory=dict)
    physics_model: dict = Field(default_factory=dict)
    execution_plan: list[dict] = Field(default_factory=list)
    tool_calls: list[ToolCallRecord] = Field(default_factory=list)
    logs: list[ProgressLog] = Field(default_factory=list)
    results: dict[str, Any] = Field(default_factory=dict)
    visualizations: dict[str, Any] = Field(default_factory=dict)
    analysis: dict = Field(default_factory=dict)
    report: str = ""
    software_versions: dict[str, str] = Field(default_factory=dict)
    error: str | None = None


class SimulationSummary(BaseModel):
    simulation_id: str
    created_at: datetime
    prompt: str
    status: str
    physics_model: str
    solver: str
    summary: dict = Field(default_factory=dict)
