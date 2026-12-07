import numpy as np
import pytest
from pydantic import ValidationError

from backend.physics.magnetic_field_models import MagneticFieldModel, build_stellarator_coils
from backend.schemas.physics import StellaratorModelParams, TraceParams
from backend.tools.coil_generator import generate_magnetic_coils
from backend.tools.magnetic_field import calculate_magnetic_field
from backend.tools.model_generator import create_stellarator_model


def test_schema_rejects_unknown_parameters():
    with pytest.raises(ValidationError):
        StellaratorModelParams(major_radius=1.0, arbitrary_code="print(1)")
    with pytest.raises(ValidationError):
        TraceParams(method="os.system")


def test_model_and_field_tools_return_physical_units():
    params = StellaratorModelParams().model_dump()
    model_output = create_stellarator_model(params)
    model = MagneticFieldModel(coil_set=model_output["coil_set"], background_field=0.5)
    coils = generate_magnetic_coils(model.coil_set)
    assert coils["coil_count"] == params["coil_count"]
    assert len(coils["centerlines"][0]) == params["segments_per_coil"]
    field = calculate_magnetic_field(model, {"resolution": 6})
    assert field["unit"] == "Tesla"
    assert np.shape(field["field_magnitude"]) == (6, 6, 6)
    assert field["max_field"] >= field["mean_field"] >= 0


def test_point_mode_field():
    model = MagneticFieldModel(coil_set=build_stellarator_coils(segments_per_coil=64), background_field=0.5)
    field = calculate_magnetic_field(model, {"mode": "points", "points": [[1.1, 0, 0], [1.0, 0, 0.1]]})
    assert len(field["field_magnitude"]) == 2
    assert field["max_field"] > 0
