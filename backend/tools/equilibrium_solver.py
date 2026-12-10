from __future__ import annotations

import numpy as np

from ..physics.validation import VerificationStatus
from ..schemas.physics import EquilibriumParams, StellaratorModelParams
from ..solvers.desc_adapter import desc_availability, solve_with_desc
from ..solvers.simsopt_adapter import simsopt_availability, solve_with_simsopt
from ..solvers.vmec_adapter import vmec_availability, solve_with_vmec


def solve_mhd_equilibrium(
    parameters: dict,
    model_params: StellaratorModelParams,
    poincare: dict | None = None,
) -> dict:
    """Run a professional solver if available, otherwise a clearly labelled simplified model.

    The simplified fallback derives geometry from actual field-line crossings; it is
    not an MHD equilibrium and never pretends to be DESC/VMEC output.
    """
    params = EquilibriumParams(**parameters)
    model = model_params.model_dump() if hasattr(model_params, "model_dump") else dict(model_params)
    availability = {
        "desc": desc_availability(),
        "vmec": vmec_availability(),
        "simsopt": simsopt_availability(),
    }
    runners = {
        "desc": solve_with_desc,
        "vmec": solve_with_vmec,
        "simsopt": solve_with_simsopt,
    }
    hints = {
        "desc": "pip install desc-opt",
        "vmec": "Install vmecpp in the dedicated MHD Python",
        "simsopt": "pip install simsopt",
    }

    if params.solver in runners:
        if not availability[params.solver].available:
            return {
                "status": "solver_unavailable",
                "solver": params.solver.upper(),
                "verification": VerificationStatus.UNVERIFIED.value,
                "message": availability[params.solver].note,
                "install_hint": hints[params.solver],
                "fallback": "Set solver='simplified' to run a clearly labelled field-line based model.",
            }
        return runners[params.solver](parameters, model)

    if params.solver == "auto":
        for name in ("desc", "vmec", "simsopt"):
            if not availability[name].available:
                continue
            result = runners[name](parameters, model)
            if result.get("status") in ("unavailable", "solver_error", "solver_timeout"):
                continue
            return result

    surfaces = []
    if poincare:
        for line in poincare["points"]:
            radii = np.asarray(line["R"], dtype=float)
            z_values = np.asarray(line["Z"], dtype=float)
            if len(radii) >= 12:
                surfaces.append(
                    {
                        "surface_id": line["line_id"],
                        "mean_R_m": float(np.mean(radii)),
                        "mean_Z_m": float(np.mean(z_values)),
                        "radial_std_m": float(np.std(radii)),
                        "n_samples": len(radii),
                    }
                )
    return {
        "status": "simplified_model_completed",
        "solver": "SimplifiedFieldLineModel",
        "is_mhd_equilibrium": False,
        "professional_solver_available": any(item.available for item in availability.values()),
        "verification": VerificationStatus.APPROXIMATE.value,
        "pressure_profile_input_Pa": params.pressure_profile,
        "n_flux_surfaces_requested": params.n_flux_surfaces,
        "surfaces": surfaces,
        "magnetic_axis": {
            "R_m": model_params.major_radius,
            "Z_m": 0.0,
            "note": "Geometric axis assumption; not computed by an equilibrium solver.",
        },
        "convergence": {"status": "not_applicable", "note": "Simplified model performs no MHD iteration."},
        "limitations": (
            "Field-line crossing geometry only. It does not solve the MHD force balance "
            "J x B = grad p and must not be interpreted as a DESC or VMEC equilibrium."
        ),
    }
