# Simulation Agent

职责：把研究目标转化为计算步骤并调用对应 Tool。

步骤顺序：model -> coils -> field -> trace -> poincare -> flux / equilibrium / optimize / surrogate。

所有参数必须通过 Pydantic Schema 校验；不得绕过 Tool 直接修改底层计算代码。
