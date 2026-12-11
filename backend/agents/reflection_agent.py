from __future__ import annotations

import copy


def propose_retry(tool_name: str, params: dict, error: str, attempt: int) -> dict:
    """Deterministic reflection: propose one bounded parameter adjustment after a failure."""
    message = str(error).lower()
    adjusted = copy.deepcopy(params)

    if "grid" in message or "resolution" in message or "safety" in message:
        if "resolution" in adjusted:
            adjusted["resolution"] = max(4, int(adjusted["resolution"]) // 2)
            reason = "降低网格分辨率以通过安全上限。"
        else:
            return {"retry": False, "reason": "错误与网格参数无关。"}
    elif "max_length" in tool_name or "step" in message or "integrat" in message:
        if "max_length" in adjusted:
            adjusted["max_length"] = max(10.0, float(adjusted["max_length"]) * 0.6)
            reason = "缩短积分长度以避开数值不稳定。"
        elif "max_step" in adjusted:
            adjusted["max_step"] = max(0.02, float(adjusted["max_step"]) * 0.5)
            reason = "减小积分步长以提高稳定性。"
        else:
            return {"retry": False, "reason": "没有可调整的积分参数。"}
    elif "equilibrium" in tool_name or "solver" in message:
        if adjusted.get("solver") in (None, "auto", "desc"):
            adjusted["solver"] = "vmec"
            reason = "切换到 VMEC++ 以避免 DESC 初始猜测失败。"
        elif adjusted.get("solver") == "vmec":
            adjusted["solver"] = "simplified"
            reason = "专业求解器均失败，降级为明确标注的简化模型。"
        else:
            return {"retry": False, "reason": "求解器失败且无可信降级路径。"}
    elif attempt == 1:
        reason = "通用单步重试：保持参数不变，排除瞬时数值异常。"
    else:
        return {"retry": False, "reason": "已达到重试上限。"}

    return {
        "retry": True,
        "attempt": attempt,
        "adjusted_params": adjusted,
        "reason": reason,
        "original_error": str(error),
    }
