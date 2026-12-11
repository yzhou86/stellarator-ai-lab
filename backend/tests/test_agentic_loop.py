from __future__ import annotations

import threading

import pytest

from backend.agents import hypothesis_agent, memory_agent, reflection_agent, verifier_agent
from backend.agents.state import AgentState
from backend.agents.workflow import _wait_for_approval, run_workflow
from backend.schemas.simulation import SimulationRequest


def _base_state() -> AgentState:
    return AgentState(
        request=SimulationRequest(prompt="计算磁场并生成 Poincare 截面", tasks=["model", "field", "poincare"])
    )


def test_workflow_emits_evidence_hypotheses_and_verification(monkeypatch):
    monkeypatch.setattr("backend.agents.llm.available", lambda: False)
    result = run_workflow(_base_state())
    assert result.status == "completed", result.error
    assert result.hypotheses
    assert result.evidence
    assert result.verification is not None
    assert result.review is not None
    assert len({item.evidence_id for item in result.evidence}) == len(result.evidence)
    assert all(call.evidence_id for call in result.tool_calls if call.execution_status == "success")
    assert result.verification.status in {"Passed", "Passed with warnings", "Failed"}


def test_memory_agent_returns_ranked_list(monkeypatch):
    monkeypatch.setattr("backend.agents.llm.available", lambda: False)
    state = _base_state()
    state.intent = {"parameters": state.request.model_params.model_dump(), "tasks": ["field"]}
    items = memory_agent.recall_experiments(state, limit=3)
    assert isinstance(items, list)
    assert len(items) <= 3
    assert all("similarity" in item for item in items)


def test_hypothesis_agent_is_bounded_and_testable(monkeypatch):
    monkeypatch.setattr("backend.agents.llm.available", lambda: False)
    state = _base_state()
    state.intent = {"parameters": state.request.model_params.model_dump(), "tasks": ["field"]}
    items = hypothesis_agent.generate_hypotheses(state)
    assert items
    for item in items:
        assert item["statement"]
        assert item["test_tool"]
        assert item["criterion"]


def test_reflection_agent_proposes_bounded_retry():
    proposal = reflection_agent.propose_retry(
        "calculate_magnetic_field", {"resolution": 16}, "grid exceeds MAX_GRID_POINTS", 1
    )
    assert proposal["retry"] is True
    assert proposal["adjusted_params"]["resolution"] == 8

    proposal = reflection_agent.propose_retry(
        "solve_mhd_equilibrium", {"solver": "desc"}, "initial guess failed", 2
    )
    assert proposal["adjusted_params"]["solver"] == "vmec"


def test_verifier_flags_failed_physics_check(monkeypatch):
    monkeypatch.setattr("backend.agents.llm.available", lambda: False)
    state = _base_state()
    state.physics_model = {"checks": {"positive_lengths": False}}
    report = verifier_agent.verify_results(state)
    assert report.status == "Failed"
    assert any(check.name == "physics:positive_lengths" and not check.passed for check in report.checks)


def test_checkpoint_requires_explicit_approval(monkeypatch):
    monkeypatch.setattr("backend.agents.llm.available", lambda: False)
    state = _base_state()
    state.request.checkpoints = ["plan"]
    state.approval_event = threading.Event()

    def approve():
        state.approval_decisions["plan"] = True
        state.approval_event.set()

    timer = threading.Timer(0.05, approve)
    timer.start()
    _wait_for_approval(state)
    timer.join()
    assert state.pending_checkpoint is None

    rejected = _base_state()
    rejected.request.checkpoints = ["plan"]
    rejected.approval_event = threading.Event()
    rejected.approval_decisions["plan"] = False
    rejected.approval_event.set()
    with pytest.raises(RuntimeError):
        _wait_for_approval(rejected)
