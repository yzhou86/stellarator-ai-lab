from backend.agents.state import AgentState
from backend.agents.workflow import run_workflow
from backend.schemas.simulation import SimulationRequest
from backend.storage import experiment_repository


def test_workflow_executes_real_tools_and_reports(monkeypatch):
    # Tests must be deterministic and offline even when .env configures an LLM.
    monkeypatch.setattr("backend.agents.llm.available", lambda: False)
    request = SimulationRequest(
        prompt="创建一个五周期仿星器模型，计算磁场并生成 Poincare 截面",
        grid_params={"x_range": (-1.2, 1.2), "y_range": (-1.2, 1.2), "z_range": (-0.4, 0.4), "resolution": 6},
        trace_params={"start_points": [[1.08, 0, 0]], "max_length": 20.0, "max_step": 0.2},
        poincare_params={"start_radius": 0.08, "start_angles_deg": [0, 90], "max_length": 40.0, "max_step": 0.2},
        tasks=["model", "field", "trace", "poincare"],
    )
    result = run_workflow(AgentState(request=request))
    assert result.status == "completed", result.error
    assert len(result.tool_calls) >= 5
    assert all(call.execution_status == "success" for call in result.tool_calls)
    assert result.results["field"]["max_field"] > 0
    assert "Biot-Savart" in result.report
    assert "verification" in result.analysis
    assert result.visualizations["poincare"]["data"]
    stored = experiment_repository.get_experiment_result(result.simulation_id)
    assert stored is not None
    assert stored["simulation_id"] == result.simulation_id
    assert stored["results"]["field"]["max_field"] > 0
