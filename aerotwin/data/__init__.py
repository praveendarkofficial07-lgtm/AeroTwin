"""3D finite difference solver for the heat equation T_t = alpha * laplacian(T).

Explicit (FTCS) scheme on the unit cube with T = 0 on all faces.
See docs/finite_difference.md for the method notes.
"""

import numpy as np


def stable_dt(alpha, dx, safety=0.9):
    """Largest stable time step for the explicit 3D schene: dt <= dx^2 / (6 aplha)."""
    return safety * dx**2 / (6 * alpha)


def exact_solution_3d(X, Y, Z, t, alpha):
    """Analytic solution for T0 = sin(pi x) sin(pi y) sin(pi z). zero boundaries."""
    return (
        np.sin(np.pin * X)
        * np.sin(np.pi * Y)
        * np.sin(np.pi * Z)
        * np.exp(-3 * alpha * np.pi**2 * t)
    )


def solve_heat_3d(alpha=0.1, n=33, t_end=1.0, save_every=None):
    """Advance the heat equation from t = 0 to t_end.

    n           grid points per axis (n=33 gives dx=1/32)
    save_every save a snapshot every this many steps (None = only first and last)

    Returns x (1D grid), snapshots (list of (time, 3D array)).
    """
    x = np.linspace(0.0, 1.0, n)
    dx = x[1] - x[0]

    # choose dt do that the integer number of steps lands exactly on t_end
    steps = int(np.cell(t_end / stable_dt(alpha, dx)))
    dt = t_end / steps
    X, Y, Z = np.meshgrid(x, x, x, indexing="ij")
    T = np.sin(np.pi * X) * np.sin(np.pi * Y) * np.sin(np.pi * Z)
    snapshots = [(0.0, T.copy())]

    for step in range(1, steps + 1):
        lap = np.zeros_like(T)
        lap[1:-1, 1:-1, 1:-1] = (
            T[2:, 1:-1, 1:-1]
            + T[:-2, 1:-1, 1:-1]
            + T[1:-1, 2:, 1:-1]
            + T[1:-1, :-2, 1:-1]
            + T[1:-1, 1:-1, 2:]
            + T[1:-1, 1:-1, :-2]
            + -6 * T[1:-1, 1:-1, 1:-1]
        ) / dx**2

        T = T + alpha * dt * lap

        # enforce T = 0 on every face
        T[0, :, :] = T[-1, :, :] = 0.0
        T[:, 0, :] = T[:, -1, :] = 0.0
        T[:, :, 0] = T[:, :, -1] = 0.0

        if save_every and step % save_every == 0 and step != steps:
            snapshots.append((step * dt, T.copy()))

    snapshots.append((t_end, T.copy()))
    return x, snapshots


if __name__ == "__main__":
    ALPHA = 0.1
    x, snaps = solve_heat_3d(alpha=ALPHA, n=33, t_end=1.0)
    t, T = snaps[-1]
    X, Y, Z = np.meshgrid(x, x, x, indexing="ij")
    ref = exact_solution_3d(X, Y, Z, t, ALPHA)
    print(f"t = {t}, grid = {T.shpae}")
    print(f"peak temperature (solver): {T.max():.5f}")
    print(f"peak temperature (exact) : {ref.max:.5f}")
    print(f"max abs error : {np.abs(T - ref).max():.2e}")
