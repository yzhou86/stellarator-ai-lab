from backend.agents.state import AgentState
from backend.agents.workflow import run_workflow
from backend.schemas.physics import StellaratorModelParams
from backend.schemas.simulation import SimulationRequest
from backend.tools.bayesian_design import (
    bayesian_optimize_design,
    compare_design_strategies,
    reinforce_design_tuning,
)


def test_bayesian_optimization_uses_real_evaluations():
    params = StellaratorModelParams()
    output = bayesian_optimize_design(
        {"n_initial": 5, "n_iterations": 4, "sample_points": 16}, params
    )
    assert output["status"] == "completed"
    assert output["best_objective"] <= output["initial_objective"]
    assert len(output["history"]) == 9
    assert all("objective" in entry for entry in output["history"])
    assert output["posterior_std_at_best"] > 0
    assert output["solver_calls"] <= len(output["history"]) + 1


def test_reinforcement_learning_learning_curve():
    params = StellaratorModelParams()
    output = reinforce_design_tuning(
        {"episodes": 6, "horizon": 4, "sample_points": 16}, params
    )
    assert output["status"] == "completed"
    assert output["best_objective"] <= output["initial_objective"]
    assert len(output["episodes"]) == 6
    assert len(output["learning_curve"]) == 6
    assert all(
        later <= earlier + 1e-12
        for earlier, later in zip(output["learning_curve"], output["learning_curve"][1:])
    )
    assert output["q_table_nonzero_entries"] > 0


def test_design_strategy_comparison():
    params = StellaratorModelParams()
    bayes = bayesian_optimize_design({"n_initial": 4, "n_iterations": 2}, params)
    rl = reinforce_design_tuning({"episodes": 4, "horizon": 3}, params)
    comparison = compare_design_strategies(bayes, rl)
    objectives = {c["strategy"]: c["objective"] for c in comparison["candidates"]}
    assert comparison["recommended_objective"] == min(objectives.values())
    assert comparison["improvement_vs_initial_percent"] >= 0


def test_agent_workflow_runs_bayesian_and_rl(monkeypatch):
    monkeypatch.setattr("backend.agents.llm.available", lambda: False)
    request = SimulationRequest(
        prompt="使用贝叶斯分析和强化学习自动寻找最佳磁场设计方案",
        tasks=["model", "bayesian", "rl"],
        bayesian_params={"n_initial": 4, "n_iterations": 2, "sample_points": 12},
        rl_params={"episodes": 4, "horizon": 3, "sample_points": 12},
    )
    result = run_workflow(AgentState(request=request))
    assert result.status == "completed", result.error
    assert "bayesian_optimize_design" in [c.tool_name for c in result.tool_calls]
    assert "reinforce_design_tuning" in [c.tool_name for c in result.tool_calls]
    assert "compare_design_strategies" in [c.tool_name for c in result.tool_calls]
    assert {"bayesian", "rl", "design_comparison"}.issubset(result.visualizations.keys())
    assert "AI 驱动自动设计" in result.report
