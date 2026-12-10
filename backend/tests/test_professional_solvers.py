from __future__ import annotations

import pytest

from backend.schemas.physics import StellaratorModelParams
from backend.solvers.base_solver import detect_all
from backend.solvers.desc_adapter import desc_availability, solve_with_desc
from backend.solvers.simsopt_adapter import simsopt_availability, solve_with_simsopt
from backend.solvers.vmec_adapter import vmec_availability, solve_with_vmec
from backend.tools.equilibrium_solver import solve_mhd_equilibrium

MODEL = StellaratorModelParams().model_dump()
EQUILIBRIUM = {"solver": "vmec", "pressure_profile": 1000.0, "n_flux_surfaces": 5}


def test_dedicated_environment_detects_all_solvers():
    status = {item.name: item.available for item in detect_all()}
    assert status == {"desc": True, "simsopt": True, "vmec": True}


@pytest.mark.skipif(not vmec_availability().available, reason="VMEC++ not installed")
def test_vmecpp_returns_real_equilibrium():
    result = solve_with_vmec(EQUILIBRIUM, MODEL)
    assert result["status"] == "mhd_equilibrium_completed"
    assert result["is_mhd_equilibrium"] is True
    assert result["equilibrium"]["edge_iota"] == pytest.approx(1.0, abs=1e-6)
    assert result["convergence"]["force_residual"] < 1e-3


@pytest.mark.skipif(not simsopt_availability().available, reason="SIMSOPT not installed")
def test_simsopt_returns_real_field_metrics():
    result = solve_with_simsopt({"solver": "simsopt"}, MODEL)
    assert result["status"] == "simsopt_field_completed"
    assert result["is_mhd_equilibrium"] is False
    assert result["magnetic_field"]["mean_abs_B_T"] > 0
    assert result["magnetic_field"]["sample_points"] > 0


@pytest.mark.skipif(not desc_availability().available, reason="DESC not installed")
def test_desc_returns_real_equilibrium():
    result = solve_with_desc({"solver": "desc", "pressure_profile": 1000.0}, MODEL)
    assert result["status"] == "mhd_equilibrium_completed"
    assert result["is_mhd_equilibrium"] is True
    assert result["convergence"]["iterations"] > 0


@pytest.mark.skipif(not desc_availability().available, reason="DESC not installed")
def test_auto_strategy_prefers_professional_solver():
    result = solve_mhd_equilibrium(
        {"solver": "auto", "pressure_profile": 1000.0, "n_flux_surfaces": 5},
        StellaratorModelParams(),
    )
    assert result["is_mhd_equilibrium"] is True
    assert result["solver"] in {"DESC", "VMEC++"}


def test_simplified_fallback_is_still_labelled():
    result = solve_mhd_equilibrium(
        {"solver": "simplified", "pressure_profile": 0.0, "n_flux_surfaces": 2},
        StellaratorModelParams(),
    )
    assert result["status"] == "simplified_model_completed"
    assert result["is_mhd_equilibrium"] is False
    assert result["professional_solver_available"] is True
