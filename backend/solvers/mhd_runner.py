"""In-process runner for DESC / SIMSOPT / VMEC++.

This module is intentionally executed by the dedicated MHD Python interpreter
(``.venv-mhd/bin/python`` by default), not by the API interpreter. It reads a
JSON payload from stdin and writes a single JSON object to stdout.
"""
from __future__ import annotations

import json
import sys


def _as_float(value, default: float) -> float:
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


def _as_int(value, default: int) -> int:
    try:
        return int(value)
    except (TypeError, ValueError):
        return default


def _context(payload: dict) -> tuple[dict, dict]:
    model = payload.get("model_params") or {}
    eq = payload.get("equilibrium_params") or {}
    return model, eq


def _run_desc(payload: dict) -> dict:
    import numpy as np
    from desc.equilibrium import Equilibrium
    from desc.geometry import FourierRZToroidalSurface

    model, eq = _context(payload)
    nfp = _as_int(model.get("field_periods"), 5)
    r0 = _as_float(model.get("major_radius"), 1.0)
    minor = _as_float(model.get("minor_radius"), 0.2)
    pressure = _as_float(eq.get("pressure_profile"), 0.0)

    surface = FourierRZToroidalSurface(NFP=nfp, M=2, N=1)
    r_lmn = np.asarray(surface.R_lmn, dtype=float).copy()
    z_lmn = np.asarray(surface.Z_lmn, dtype=float).copy()
    # DESC's default surface has R00=10 and a circular m=-1 coefficient of 1.
    r_lmn[2] = r0
    z_lmn[4] = -minor
    boundary = FourierRZToroidalSurface(
        R_lmn=r_lmn,
        Z_lmn=z_lmn,
        modes_R=surface.R_basis.modes[:, 1:],
        modes_Z=surface.Z_basis.modes[:, 1:],
        NFP=nfp,
        M=2,
        N=1,
    )

    equilibrium = Equilibrium(
        Psi=1.0,
        NFP=nfp,
        L=4,
        M=4,
        N=1,
        surface=boundary,
        pressure=np.array([pressure]),
        iota=np.array([1.0]),
    )
    _, result = equilibrium.solve(
        verbose=0, ftol=1e-3, xtol=1e-3, gtol=1e-3, maxiter=12
    )
    residual = np.abs(np.asarray(result.fun, dtype=float))
    residual = residual[np.isfinite(residual)]
    rms = float(np.sqrt(np.mean(residual**2))) if residual.size else 0.0
    peak = float(np.max(residual)) if residual.size else 0.0
    converged = bool(result.success) and peak < 1.0
    stride = max(1, residual.size // 96)
    residual_samples = residual[::stride][:96]

    return {
        "status": "mhd_equilibrium_completed" if converged else "mhd_equilibrium_partial",
        "solver": "DESC",
        "is_mhd_equilibrium": True,
        "verification": "Verified" if converged else "Approximate",
        "message": (
            "DESC solved the fixed-boundary ideal MHD force-balance problem."
            if converged
            else "DESC returned an equilibrium candidate with a large force residual."
        ),
        "convergence": {
            "converged": converged,
            "iterations": int(result.nit),
            "optimizer_message": str(result.message),
            "force_residual_rms": rms,
            "force_residual_max": peak,
            "force_residual_samples": residual_samples.tolist(),
        },
        "equilibrium": {
            "field_periods": nfp,
            "spectral_L": 4,
            "spectral_M": 4,
            "spectral_N": 1,
            "pressure_profile_Pa": pressure,
            "iota_target": 1.0,
            "major_radius_m": r0,
            "minor_radius_m": minor,
        },
        "limitations": (
            "Fixed-boundary DESC solution with a simplified Fourier boundary derived "
            "from major radius, minor radius and field periods; it is not reconstructed "
            "from the discrete coil geometry."
        ),
    }


def _run_simsopt(payload: dict) -> dict:
    import numpy as np
    from simsopt.field import BiotSavart, Coil, Current
    from simsopt.geo import CurveXYZFourier

    model, eq = _context(payload)
    r0 = _as_float(model.get("major_radius"), 1.0)
    minor = _as_float(model.get("minor_radius"), 0.2)
    nfp = _as_int(model.get("field_periods"), 5)
    n_coils = _as_int(model.get("coil_count"), 10)
    current = _as_float(model.get("coil_current"), 50_000.0)
    radius_scale = _as_float(model.get("coil_radius_scale"), 1.8)
    tilt = _as_float(model.get("tilt_amplitude"), 0.42)
    coil_radius = minor * radius_scale

    curves = []
    for index in range(n_coils):
        phi = 2.0 * np.pi * index / n_coils
        center_radius = r0 + minor * 0.05 * tilt * np.sin(nfp * phi)
        curve = CurveXYZFourier(quadpoints=64, order=1)
        curve.x = np.array(
            [
                center_radius * np.cos(phi),
                0.0,
                coil_radius * np.cos(phi),
                center_radius * np.sin(phi),
                0.0,
                coil_radius * np.sin(phi),
                0.0,
                coil_radius,
                0.0,
            ]
        )
        curves.append(curve)

    coils = [Coil(curve, Current(current)) for curve in curves]
    field = BiotSavart(coils)

    n_theta = 12
    n_phi = max(nfp * 3, 12)
    theta = np.linspace(0.0, 2.0 * np.pi, n_theta, endpoint=False)
    phi = np.linspace(0.0, 2.0 * np.pi, n_phi, endpoint=False)
    pp, tt = np.meshgrid(phi, theta, indexing="ij")
    sample_radius = 0.6 * minor
    points = np.stack(
        [
            (r0 + sample_radius * np.cos(tt.ravel())) * np.cos(pp.ravel()),
            (r0 + sample_radius * np.cos(tt.ravel())) * np.sin(pp.ravel()),
            sample_radius * np.sin(tt.ravel()),
        ],
        axis=1,
    )
    field.set_points(points)
    b = np.asarray(field.B(), dtype=float)
    magnitude = np.linalg.norm(b, axis=1)
    mean_b = float(np.mean(magnitude))
    std_b = float(np.std(magnitude))

    return {
        "status": "simsopt_field_completed",
        "solver": "SIMSOPT",
        "is_mhd_equilibrium": False,
        "verification": "Verified",
        "message": "SIMSOPT computed the vacuum magnetic field of the coil set with Biot-Savart.",
        "magnetic_field": {
            "sample_points": int(len(points)),
            "coils": int(n_coils),
            "mean_abs_B_T": mean_b,
            "std_abs_B_T": std_b,
            "max_abs_B_T": float(np.max(magnitude)),
            "field_uniformity": float(std_b / mean_b) if mean_b > 0 else None,
        },
        "limitations": (
            "Vacuum field calculation only. It does not solve the MHD force balance "
            "J x B = grad p and must not be reported as a plasma equilibrium."
        ),
    }


def _run_vmecpp(payload: dict) -> dict:
    import numpy as np
    import vmecpp

    model, eq = _context(payload)
    nfp = _as_int(model.get("field_periods"), 5)
    r0 = _as_float(model.get("major_radius"), 1.0)
    minor = _as_float(model.get("minor_radius"), 0.2)
    tilt = _as_float(model.get("tilt_amplitude"), 0.42)
    pressure = _as_float(eq.get("pressure_profile"), 0.0)

    mpol = 4
    ntor = 2
    rbc = np.zeros((mpol, 2 * ntor + 1))
    zbs = np.zeros_like(rbc)
    rbc[0, ntor] = r0
    rbc[1, ntor] = minor
    rbc[1, ntor + 1] = minor * tilt
    zbs[1, ntor] = minor
    raxis_c = np.zeros(ntor + 1)
    raxis_c[0] = r0
    zaxis_s = np.zeros(ntor + 1)

    vmec_input = vmecpp.VmecInput(
        nfp=nfp,
        mpol=mpol,
        ntor=ntor,
        ns_array=np.array([9]),
        ftol_array=np.array([1e-4]),
        niter_array=np.array([60]),
        phiedge=1.0,
        ncurr=0,
        am=np.array([pressure]),
        ai=np.array([1.0]),
        rbc=rbc,
        zbs=zbs,
        raxis_c=raxis_c,
        zaxis_s=zaxis_s,
        return_outputs_even_if_not_converged=True,
    )
    output = vmecpp.run(vmec_input, verbose=0)
    wout = output.wout
    iota = np.asarray(wout.iotaf, dtype=float)
    beta = np.asarray(wout.beta_vol, dtype=float)
    residual = max(
        float(np.asarray(wout.fsqr, dtype=float).max()),
        float(np.asarray(wout.fsqz, dtype=float).max()),
        float(np.asarray(wout.fsql, dtype=float).max()),
    )
    converged = np.isfinite(residual) and residual < 1e-3

    return {
        "status": "mhd_equilibrium_completed" if converged else "mhd_equilibrium_partial",
        "solver": "VMEC++",
        "is_mhd_equilibrium": True,
        "verification": "Verified" if converged else "Approximate",
        "message": (
            "VMEC++ solved the fixed-boundary stellarator equilibrium."
            if converged
            else "VMEC++ returned an equilibrium candidate above the force tolerance."
        ),
        "convergence": {
            "converged": converged,
            "iterations": int(np.asarray(wout.niter, dtype=float).max()),
            "force_residual": residual,
        },
        "equilibrium": {
            "field_periods": nfp,
            "edge_iota": float(iota[-1]) if iota.size else None,
            "volume_average_beta": float(beta[-1]),
            "aspect_ratio": float(np.asarray(wout.aspect, dtype=float).ravel()[0]),
            "major_radius_m": float(np.asarray(wout.Rmajor_p, dtype=float).ravel()[0]),
            "minor_radius_m": float(np.asarray(wout.Aminor_p, dtype=float).ravel()[0]),
            "field_strength_T": float(np.asarray(wout.b0, dtype=float).ravel()[0]),
            "pressure_profile_Pa": pressure,
        },
        "radial_profiles": {
            "coordinate": "normalized sqrt(toroidal flux)",
            "s": np.linspace(0.0, 1.0, len(iota)).tolist(),
            "iota": iota.tolist(),
            "beta": beta.tolist(),
        },
        "limitations": (
            "Small-resolution fixed-boundary VMEC++ solve using a Fourier boundary "
            "derived from the initial configuration; coil geometry is not imposed as "
            "a free-boundary condition."
        ),
    }


RUNNERS = {
    "desc": _run_desc,
    "simsopt": _run_simsopt,
    "vmec": _run_vmecpp,
}


def main() -> None:
    try:
        payload = json.loads(sys.stdin.read())
    except json.JSONDecodeError as exc:
        print(json.dumps({"status": "solver_error", "message": f"Invalid payload: {exc}"}))
        return
    solver = payload.get("solver")
    runner = RUNNERS.get(solver)
    if runner is None:
        print(json.dumps({"status": "solver_error", "message": f"Unknown solver: {solver}"}))
        return
    try:
        result = runner(payload)
    except Exception as exc:  # noqa: BLE001 - report library errors to the API
        result = {
            "status": "solver_error",
            "solver": solver,
            "message": f"{solver} failed: {type(exc).__name__}: {exc}",
        }
    print(json.dumps(result, allow_nan=False))


if __name__ == "__main__":
    main()
