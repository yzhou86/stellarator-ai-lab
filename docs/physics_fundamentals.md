# 物理基础

## 毕奥-萨伐尔定律

```math
\mathbf{B}(\mathbf r)=\frac{\mu_0 I}{4\pi}\oint \frac{d\mathbf l\times(\mathbf r-\mathbf r')}{|\mathbf r-\mathbf r'|^3}
```

`mu0 = 4π×10⁻⁷ T·m/A`。线圈离散为有限线段后矢量叠加。解析基准：圆形线圈轴线上

```math
B_z(z)=\frac{\mu_0 I R^2}{2(R^2+z^2)^{3/2}}
```

后端测试 `test_biot_savart.py` 会对比数值积分与解析解，误差超过 2% 即判定失败。

## 磁力线

```math
\frac{d\mathbf r}{ds}=\frac{\mathbf B(\mathbf r)}{|\mathbf B(\mathbf r)|}
```

`s` 为弧长 [m]。使用 `scipy.integrate.solve_ivp` 的 RK45 自适应积分。

## Poincaré 截面

柱坐标 `R=√(x²+y²)`、`φ=atan2(y,x)`。在 `φ=φ₀+2πk/N` 的对称面上记录 `(R,Z)` 交点。
旋转变换 ι 由交点处极角对环向角的线性回归估计。

## 模型层次

1. 环形背景场 `Bφ = B0 R0/R`（教学近似）。
2. 螺旋绕组线圈的 Biot-Savart 场（默认）。
3. 基于交点的磁通面拓扑启发式分析。
4. DESC / VMEC++ 专业平衡（专用 Python 3.12 环境真实求解，缺失时明确降级）。
5. SciPy 优化与代理模型（数学演示指标）。
