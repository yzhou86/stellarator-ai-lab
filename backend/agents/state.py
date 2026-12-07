from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Callable

from ..physics.magnetic_field_models import MagneticFieldModel
from ..schemas.simulation import ProgressLog, SimulationRequest
from ..schemas.tool import ToolCallRecord


@dataclass
class AgentState:
    request: SimulationRequest
    simulation_id: str = field(default_factory=lambda: uuid.uuid4().hex[:16])
    created_at: datetime = field(default_factory=datetime.now)
    status: str = "pending"
    intent: dict[str, Any] = field(default_factory=dict)
    physics_model: dict[str, Any] = field(default_factory=dict)
    plan: list[dict[str, Any]] = field(default_factory=list)
    logs: list[ProgressLog] = field(default_factory=list)
    tool_calls: list[ToolCallRecord] = field(default_factory=list)
    results: dict[str, Any] = field(default_factory=dict)
    visualizations: dict[str, Any] = field(default_factory=dict)
    analysis: dict[str, Any] = field(default_factory=dict)
    report: str = ""
    error: str | None = None
    magnetic_model: MagneticFieldModel | None = None
    on_log: Callable[[ProgressLog], None] | None = None

    def log(self, stage: str, message: str, level: str = "info") -> None:
        entry = ProgressLog(timestamp=datetime.now(), stage=stage, message=message, level=level)
        self.logs.append(entry)
        if self.on_log:
            self.on_log(entry)
