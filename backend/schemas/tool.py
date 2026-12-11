from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, Field


class ToolCallRecord(BaseModel):
    tool_name: str
    input_parameters: dict
    execution_status: str
    execution_time: float
    output_summary: dict
    error: str | None = None
    evidence_id: str = ""
    retry_count: int = 0
    started_at: datetime = Field(default_factory=datetime.now)


class ToolDefinition(BaseModel):
    name: str
    description: str
    input_schema: dict
    units: dict[str, str] = Field(default_factory=dict)
    limitations: str = ""
