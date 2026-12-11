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
    checkpoints: list[str] = Field(default_factory=list, max_length=4)


class ProgressLog(BaseModel):
    timestamp: datetime
    stage: str
    message: str
    level: str = "info"


class EvidenceRecord(BaseModel):
    evidence_id: str
    tool_name: str
    simulation_id: str
    summary: dict
    execution_status: str
    created_at: datetime = Field(default_factory=datetime.now)


class HypothesisRecord(BaseModel):
    hypothesis_id: str
    statement: str
    rationale: str
    test_tool: str
    criterion: str
    status: str = "proposed"
    evidence_ids: list[str] = Field(default_factory=list)


class VerificationCheck(BaseModel):
    name: str
    passed: bool
    severity: str = "error"
    message: str
    evidence_ids: list[str] = Field(default_factory=list)


class VerificationReport(BaseModel):
    status: str
    checks: list[VerificationCheck] = Field(default_factory=list)
    verdict: str = ""


class ReviewReport(BaseModel):
    status: str
    issues: list[str] = Field(default_factory=list)
    suggestions: list[str] = Field(default_factory=list)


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
    evidence: list[EvidenceRecord] = Field(default_factory=list)
    hypotheses: list[HypothesisRecord] = Field(default_factory=list)
    experiment_memory: list[dict] = Field(default_factory=list)
    reflections: list[dict] = Field(default_factory=list)
    verification: VerificationReport | None = None
    review: ReviewReport | None = None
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
