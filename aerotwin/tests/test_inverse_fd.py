import numpy as np

from ml.inverse_fd import fit_alpha_fd


def test_fd_recovers_alpha_clean():
    d = np.load("data/inverse_alpha0p05_noise0.npz")
    true_a = float(d["true_alpha"])
    est_a, res = fit_alpha_fd(d["pts"], d["temps"], init_alpha=0.02)
    assert res.success
    assert abs(est_a - true_a) / true_a < 0.01


def test_fd_returns_finite_alpha_noisy():
    d = np.load("data/inverse_alpha0p05_noise2.npz")
    true_a = float(d["true_alpha"])
    est_a, res = fit_alpha_fd(d["pts"], d["temps"], init_alpha=0.2)
    assert np.isfinite(est_a)
    assert est_a > 0
    assert abs(est_a - true_a) / true_a < 0.15
