import numpy as np

from backend.physics.magnetic_field_models import CoilSet, MagneticFieldModel
from backend.physics.numerical_methods import trace_field_line


def _toroidal_model() -> MagneticFieldModel:
    coil_set = CoilSet(
        coils=[], major_radius=1.0, minor_radius=0.2, field_periods=5,
        geometry_type="background_only", parameters={},
    )
    return MagneticFieldModel(coil_set=coil_set, background_field=1.0)


def test_pure_toroidal_field_line_is_closed_circle():
    model = _toroidal_model()
    result = trace_field_line([1.1, 0.0, 0.0], model, max_length=20.0, max_step=0.05)
    points = result.points
    assert result.success
    assert result.status == "max_length_reached"
    radii = np.hypot(points[:, 0], points[:, 1])
    assert np.std(radii) < 1e-8
    assert np.max(np.abs(points[:, 2])) < 1e-8


def test_integration_step_convergence():
    model = _toroidal_model()
    coarse = trace_field_line([1.1, 0.0, 0.0], model, max_length=6.0, max_step=0.4)
    fine = trace_field_line([1.1, 0.0, 0.0], model, max_length=6.0, max_step=0.05)
    assert np.linalg.norm(coarse.points[-1] - fine.points[-1]) < 0.05


def test_low_field_region_terminates():
    coil_set = CoilSet(coils=[], major_radius=1.0, minor_radius=0.2, field_periods=5,
                       geometry_type="zero_field", parameters={})
    model = MagneticFieldModel(coil_set=coil_set, background_field=0.0)
    result = trace_field_line([1.1, 0.0, 0.0], model, max_length=5.0)
    assert result.status == "low_field"
