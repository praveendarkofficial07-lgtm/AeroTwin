import numpy as np
import pytest

pytest.importorskip("deepxde")
from physics.pinn_deepxde import exact, run


def test_exact_solution_values():
    pts = np.array([[0.0, 0.5, 0.5, 0.3], [0.5, 0.5, 0.5, 0.0]])
    out = exact(pts)
    assert abs(out[0, 0]) < 1e-12      # zero on a face
    assert out[1, 0] == pytest.approx(1.0)  # peak at t = 0


def test_smoke_40_iterations():
    r = run(iterations=40, num_domain=200, num_boundary=100, num_initial=50, n_eval=500)
    for key in ("rel_l2", "mean_abs_error", "mean_residual", "max_residual", "final_loss"):
        assert np.isfinite(r[key])
    assert r["iterations"] == 40
