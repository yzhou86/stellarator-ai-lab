from __future__ import annotations

from fastapi import APIRouter

from ..agents import llm
from ..config import llm_config
from ..solvers.base_solver import detect_all

router = APIRouter(prefix="/api", tags=["agents"])


@router.get("/system/status")
async def system_status() -> dict:
    config = llm_config()
    return {
        "llm": {
            "configured": llm.available(),
            "mode": "LLM-assisted intent parsing + explanation" if llm.available() else "deterministic offline planner",
            "model": config["model"],
            "base_url": config["base_url"],
        },
        "solvers": [solver.__dict__ for solver in detect_all()],
        "agent_roles": [
            {"name": "Master Agent", "role": "意图识别、任务编排与报告汇总"},
            {"name": "Physics Agent", "role": "物理模型选择与参数校验"},
            {"name": "Memory Agent", "role": "检索相似历史实验作为规划记忆"},
            {"name": "Hypothesis Agent", "role": "生成可检验假设与判据"},
            {"name": "Simulation Agent", "role": "计算步骤规划"},
            {"name": "Reflection Agent", "role": "工具失败后的有界反思与重试"},
            {"name": "Analysis Agent", "role": "物理指标与拓扑分析"},
            {"name": "Verifier Agent", "role": "数值、物理与证据链独立验证"},
            {"name": "Explanation Agent", "role": "科学解释与报告生成"},
            {"name": "Reviewer Agent", "role": "报告与证据一致性审查"},
        ],
        "physics_results_source": "实际数值计算（NumPy/SciPy），LLM 不生成物理数值",
    }


@router.get("/prompt-templates")
async def prompt_templates() -> list[dict]:
    return [
        {"id": 1, "title": "创建仿星器模型", "prompt": "创建一个简化的五周期仿星器模型，Major Radius = 1.0 m，Minor Radius = 0.2 m，Field Periods = 5，Coil Count = 10，生成三维线圈结构并解释场周期。"},
        {"id": 2, "title": "计算三维磁场", "prompt": "使用当前仿星器模型和 Biot-Savart Law 计算三维磁场分布，展示 Bx、By、Bz 和 Magnetic Field Magnitude，分析磁场变化。"},
        {"id": 3, "title": "追踪磁力线", "prompt": "从当前仿星器模型中选择多个初始位置追踪磁力线，使用 Runge-Kutta 积分，分析磁力线是否保持在约束区域内。"},
        {"id": 4, "title": "生成 Poincaré 截面", "prompt": "对当前磁场模型生成 Poincare Section，记录多次截面交点，分析是否形成嵌套磁通面以及是否存在磁岛。"},
        {"id": 5, "title": "运行 MHD 平衡", "prompt": "尝试对当前仿星器模型运行 MHD Equilibrium，优先调用 DESC，解释平衡求解器状态。"},
        {"id": 6, "title": "优化磁场", "prompt": "使用 SciPy 优化当前仿星器线圈参数，记录每轮目标函数，并对比优化前后磁场结构。"},
        {"id": 7, "title": "AI 科学计算", "prompt": "分析当前仿真数据，使用仿真参数训练一个物理代理模型，并用测试集验证预测准确性。"},
        {"id": 8, "title": "完整 Demo（含 AI 自动设计）", "prompt": "Build a five-period stellarator, calculate its magnetic field, trace field lines, generate Poincare sections, then use Bayesian analysis and reinforcement learning to automatically tune coil parameters and recommend the best magnetic field design."},
        {"id": 9, "title": "贝叶斯分析自动寻优", "prompt": "使用贝叶斯分析自动调整当前仿星器的线圈倾角、电流和线圈半径，寻找场均匀性最佳设计方案，并展示高斯过程后验与 Expected Improvement 收敛过程。"},
        {"id": 10, "title": "强化学习参数调整", "prompt": "使用强化学习 Q-learning 驱动 Agent 自动调整仿星器设计参数，记录每个 episode 的奖励与目标函数，并给出最优配置。"},
        {"id": 11, "title": "贝叶斯 + RL 联合设计", "prompt": "基于当前初始构型，通过 AI Agent 同时使用贝叶斯分析和强化学习进行自动参数调整，对比两种方法并推荐最佳磁场设计方案。"},
        {"id": 12, "title": "Agentic 科研闭环", "prompt": "检索相似历史实验，提出可检验假设，执行真实磁场与 MHD 平衡计算，独立验证证据链，并生成带 Reviewer 审查意见的科学报告。"},
    ]
