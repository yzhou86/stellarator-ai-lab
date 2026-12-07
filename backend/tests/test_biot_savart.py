import numpy as np

from backend.physics.biot_savart import biot_savart_field, circular_coil_axis_field
from backend.physics.validation import circular_coil_analytic_check


def test_circular_coil_axis_analytic_agreement():
    check = circular_coil_analytic_check()
    assert check["status"] == "Verified"
    assert check["max_relative_error"] < 0.02


def test_biot_savart_symmetry():
    radius, current = 0.35, 50_000.0
    angles = np.linspace(0, 2 * np.pi, 400, endpoint=False)
    coil = np.stack((radius * np.cos(angles), radius * np.sin(angles), np.zeros(len(angles))), axis=-1)
    z = 0.25
    b = biot_savart_field(coil, current, np.array([[0, 0, z], [0, 0, -z]]))
    assert abs(b[0, 2] - b[1, 2]) < 1e-12
    assert np.max(np.abs(b[:, :2])) < 1e-9


def test_superposition():
    radius, current = 0.4, 80_000.0
    angles = np.linspace(0, 2 * np.pi, 300, endpoint=False)
    coil = np.stack((radius * np.cos(angles), radius * np.sin(angles), np.zeros(len(angles))), axis=-1)
    points = np.array([[0.1, 0.2, 0.3], [0.5, -0.2, -0.1]])
    single = biot_savart_field(coil, current, points)
    doubled = biot_savart_field(coil, 2 * current, points)
    assert np.allclose(doubled, 2 * single, rtol=1e-10, atol=1e-14)
    analytic_circular_coil_axis_field = circular_coil_axis_field(current, radius, 0.0)
    assert analytic_circular_coil_axis_field > 0
