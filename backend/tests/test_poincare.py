import numpy as np

from backend.physics.magnetic_field_models import CoilSet, MagneticFieldModel
from backend.tools.poincare_analyzer import generate_poincare_section


def test_poincare_crossings_are_periodic_for_toroidal_field():
    coil_set = CoilSet(
        coils=[], major_radius=1.0, minor_radius=0.2, field_periods=5,
        geometry_type="background_only", parameters={},
    )
    model = MagneticFieldModel(coil_set=coil_set, background_field=1.0)
    output = generate_poincare_section(
        model,
        {
            "start_radius": 0.1,
            "start_angles_deg": [0, 90],
            "toroidal_plane_deg": 0.0,
            "max_length": 100.0,
            "max_step": 0.1,
        },
    )
    assert output["crossing_count"] > 20
    for line in output["points"]:
        radii = np.asarray(line["R"])
        z_values = np.asarray(line["Z"])
        assert np.std(radii) < 1e-6
        assert np.std(z_values) < 1e-6
        assert line["iota"] is not None
        assert abs(line["iota"]) < 1e-3
