"""Run the complete five-period stellarator demo from the command line."""

from backend.agents.state import AgentState
from backend.agents.workflow import run_workflow
from backend.schemas.simulation import SimulationRequest

DEMO_PROMPT = (
    "Build a five-period stellarator, calculate its magnetic field, trace field lines, "
    "generate Poincare sections, solve a real MHD equilibrium with the installed "
    "professional solver, then use Bayesian analysis and reinforcement learning "
    "to automatically tune coil parameters and recommend the best design."
)

if __name__ == "__main__":
    result = run_workflow(
        AgentState(
            request=SimulationRequest(
                prompt=DEMO_PROMPT,
                tasks=["model", "field", "trace", "poincare", "equilibrium", "bayesian", "rl"],
                cache_key="demo_v3",
            )
        )
    )
    print(f"status: {result.status}")
    print(f"simulation_id: {result.simulation_id}")
    print(f"verification: {result.analysis.get('verification')}")
    print(f"tool calls: {len(result.tool_calls)}")
    print(f"report saved in data/results/{result.simulation_id}.json")
    if result.error:
        print(f"error: {result.error}")
