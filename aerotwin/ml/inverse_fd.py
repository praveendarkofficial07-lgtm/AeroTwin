"""Classical non-neural inverse baseline using scipy least_squares.

Fits thermal diffusivity (alpha) by comparing sensor readings with the
forward heat solution for trial alpha values.

Run from the project root:
    python -m ml.inverse_fd
"""

import numpy as np
from scipy.optimize import least_squares


def forward_mode(pts: np.ndarray, alpha: float) -> np.ndarray:
    """Analytical/FD-reference forward solution for the 3D heat cube."""
    x, y, z, t = pts[:, 0], pts[:, 1], pts[:, 2], pts[:, 3]
    spatial = np.sin(np.pi * x) * np.sin(np.pi * y) * np.sin(np.pi * z)
    return spatial * np.exp(-3.0 * alpha * (np.pi ** 2) * t)


def fit_alpha_fd(
    pts: np.ndarray,
    temps: np.ndarray,
    init_alpha: float = 0.02,
    bounds=(1e-5, 1.0),
):
    """Fit alpha by nonlinear least squares. Returns (alpha_hat, scipy_result)."""
    temps = np.asarray(temps, dtype=np.float64).ravel()

    def residuals(params):
        a = float(params[0])
        return forward_mode(pts, a) - temps

    res = least_squares(residuals, x0=[init_alpha], bounds=bounds)
    return float(res.x[0]), res


if __name__ == "__main__":
    for fname in (
        "data/inverse_alpha0p05_noise0.npz",
        "data/inverse_alpha0p05_noise2.npz",
        "data/inverse_alpha0p05_noise5.npz",
    ):
        d = np.load(fname)
        true_a = float(d["true_alpha"])
        est_a, _ = fit_alpha_fd(d["pts"], d["temps"], init_alpha=0.02)
        err = abs(est_a - true_a) / true_a
        print(f"{fname}: true={true_a:.4f} | recovered={est_a:.5f} | rel_err={err:.2%}")
