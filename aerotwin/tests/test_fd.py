import numpy as np

from data.fd_solver import exact_solution_3d, solve_heat_3d, stable_dt

ALPHA = 0.1


def max_error(n, t_end=1.0):
    x, snaps = solve_heat_3d(alpha=ALPHA, n=n, t_end=t_end)
    t, T = snaps[-1]
    X, Y, Z = np.meshgrid(x, x, x, indexing="ij")
    return np.abs(T - exact_solution_3d(X, Y, Z, t, ALPHA)).max()


def test_matches_exact_solution():
    assert max_error(33) < 1e-3


def test_error_shrinks_on_finer_grid():
    errors = [max_error(n) for n in (9, 17, 33)]
    print("errors", errors)
    assert errors[0] > errors[1] > errors[2]


def test_boundaries_stay_zero():
    _, snaps = solve_heat_3d(alpha=ALPHA, n=17, t_end=0.5)
    T = snaps[-1][1]
    for face in (T[0], T[-1], T[:, 0], T[:, -1], T[:, :, 0], T[:, :, -1]):
        assert np.all(face == 0.0)


def test_heat_decays_over_time():
    _, snaps = solve_heat_3d(alpha=ALPHA, n=17, t_end=1.0, save_every=20)
    peaks = [T.max() for _, T in snaps]
    assert all(a > b for a, b in zip(peaks, peaks[1:]))


def test_time_step_is_stable():
    dx = 1 / 32
    assert stable_dt(ALPHA, dx) <= dx**2 / (6 * ALPHA)
