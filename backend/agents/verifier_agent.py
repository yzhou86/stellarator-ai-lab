from __future__ import annotations

from ..schemas.simulation import ReviewReport, VerificationCheck, VerificationReport
from .state import AgentState


def _check(name: str, passed: bool, message: str, evidence_ids: list[str], severity: str = "error") -> VerificationCheck:
    return VerificationCheck(
        name=name,
        passed=bool(passed),
        severity=severity,
        message=message,
        evidence_ids=evidence_ids,
    )


def verify_results(state: AgentState) -> VerificationReport:
    """Independently check numerical, physical and evidence consistency."""
    checks: list[VerificationCheck] = []
    evidence_ids = [call.evidence_id for call in state.tool_calls if call.evidence_id]

    failures = [call for call in state.tool_calls if call.execution_status != "success"]
    checks.append(
        _check(
            "tool_execution",
            not failures,
            "所有工具调用成功" if not failures else f"{len(failures)} 次工具调用最终失败",
            [call.evidence_id for call in failures if call.evidence_id],
        )
    )

    physics_checks = state.physics_model.get("checks", {})
    for name, passed in physics_checks.items():
        checks.append(_check(f"physics:{name}", passed, name, evidence_ids))

    field = state.results.get("field")
    if field:
        checks.append(
            _check(
                "biot_savart_benchmark",
                field.get("validation") == "Verified",
                field.get("validation", "Unknown"),
                evidence_ids,
            )
        )

    equilibrium = state.results.get("equilibrium")
    if equilibrium:
        is_mhd = bool(equilibrium.get("is_mhd_equilibrium"))
        convergence = equilibrium.get("convergence", {})
        converged = bool(convergence.get("converged"))
        checks.append(
            _check(
                "equilibrium_claim",
                (not is_mhd) or converged,
                (
                    f"{equilibrium.get('solver')} 真实 MHD 平衡且收敛"
                    if is_mhd and converged
                    else f"{equilibrium.get('solver')} 未声明为真实平衡或未收敛"
                ),
                evidence_ids,
                severity="error" if is_mhd else "warning",
            )
        )

    for key in ("optimization", "bayesian", "rl"):
        result = state.results.get(key)
        if not result:
            continue
        improvement = result.get("improvement_percent", 0.0)
        calls = result.get("evaluation_count") or result.get("solver_calls") or 0
        checks.append(
            _check(
                f"{key}:real_evaluation",
                calls > 0 and float(improvement) >= -1e-9,
                f"真实求解器调用 {calls} 次，改善 {improvement:.3f}%",
                evidence_ids,
            )
        )

    if "poincare" in state.results:
        crossings = state.results["poincare"].get("crossing_count", 0)
        checks.append(
            _check(
                "poincare_sample_size",
                crossings >= 40,
                f"Poincaré 交点数 {crossings}",
                evidence_ids,
                severity="warning",
            )
        )

    if "surrogate" in state.results:
        r2 = state.results["surrogate"].get("test_r2")
        checks.append(
            _check(
                "surrogate_test_r2",
                isinstance(r2, (int, float)) and r2 == r2,
                f"测试集 R2={r2}",
                evidence_ids,
                severity="warning",
            )
        )

    checks.append(
        _check(
            "evidence_chain",
            bool(evidence_ids) and len(evidence_ids) == len([c for c in state.tool_calls if c.execution_status == "success"]),
            f"已生成 {len(evidence_ids)} 条证据记录",
            evidence_ids,
        )
    )

    errors = [c for c in checks if not c.passed and c.severity == "error"]
    warnings = [c for c in checks if not c.passed and c.severity == "warning"]
    if errors:
        status = "Failed"
        verdict = f"验证未通过：{len(errors)} 项错误，{len(warnings)} 项警告。"
    elif warnings:
        status = "Passed with warnings"
        verdict = f"核心验证通过，但有 {len(warnings)} 项警告需要解释。"
    else:
        status = "Passed"
        verdict = "全部验证检查通过。"
    return VerificationReport(status=status, checks=checks, verdict=verdict)


def review_report(state: AgentState) -> ReviewReport:
    """Review the generated report for evidence consistency and forbidden claims."""
    report = state.report or ""
    issues: list[str] = []
    suggestions: list[str] = []

    required = [
        state.physics_model.get("solver_name", ""),
        state.analysis.get("verification", ""),
    ]
    for token in required:
        if token and token not in report:
            issues.append(f"报告缺少关键标识：{token}")

    if state.verification and state.verification.status == "Failed" and "验证未通过" not in report:
        issues.append("验证器判定失败，但报告未显著提示。")

    equilibrium = state.results.get("equilibrium")
    if equilibrium and equilibrium.get("is_mhd_equilibrium") is False:
        if "非 MHD 平衡" not in report and "不是" not in report:
            suggestions.append("建议在报告中更明确说明 SIMSOPT/简化模型不是 MHD 平衡。")

    if not state.evidence:
        issues.append("报告没有可追溯的证据链。")

    if not state.report.strip():
        issues.append("报告为空。")

    status = "Passed" if not issues else "Needs revision"
    return ReviewReport(status=status, issues=issues, suggestions=suggestions)
