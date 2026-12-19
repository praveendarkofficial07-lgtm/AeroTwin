"""Reference solution for a cube with one hot wall, from the finite difference scheme.

Case: T = 0 everywhere at t = 0. The face x = 0 is held at T = 1 (the hot wall) and the
other five faces are held at T = 0, so heat flows in from the hot wall. By the maximum
principle the temperature must stay between 0 and 1 everywhere, at every time.

Run from the project folder:  python -m data.generate_hotwall
"""

import numpy as np

from data.fd_solver import stable_dt

ALPHA = 0.1
OUT_PATH = "data/reference_hotwall.npz"


def apply_boundary(T):
    """Cold faces first, then the hot wall, so the hot wall wins along shared edges."""
    T[-1, :, :] = 0.0
    T[:, 0, :] = T[:, -1, :] = 0.0
    T[:, :, 0] = T[:, :, -1] = 0.0
    T[0, :, :] = 1.0


def solve_hotwall(alpha=ALPHA, n=33, t_end=1.0, n_snapshots=11):
    """Returns the grid x, the snapshot times and the field T[time, x, y, z]."""
    x = np.linspace(0.0, 1.0, n)
    dx = x[1] - x[0]
    steps_per_snapshot = int(np.ceil(t_end / stable_dt(alpha, dx) / (n_snapshots - 1)))
    steps = steps_per_snapshot * (n_snapshots - 1)
    dt = t_end / steps

    T = np.zeros((n, n, n))
    apply_boundary(T)
    times = [0.0]
    snapshots = [T.copy()]
    for step in range(1, steps + 1):
        lap = np.zeros_like(T)
        lap[1:-1, 1:-1, 1:-1] = (
            T[2:, 1:-1, 1:-1] + T[:-2, 1:-1, 1:-1]
            + T[1:-1, 2:, 1:-1] + T[1:-1, :-2, 1:-1]
            + T[1:-1, 1:-1, 2:] + T[1:-1, 1:-1, :-2]
            - 6 * T[1:-1, 1:-1, 1:-1]
        ) / dx**2
        T = T + alpha * dt * lap
        apply_boundary(T)
        if step % steps_per_snapshot == 0:
            times.append(step * dt)
            snapshots.append(T.copy())
    return x, np.array(times), np.array(snapshots)


def main():
    x, times, T = solve_hotwall()
    np.savez_compressed(
        OUT_PATH,
        x=x,
        times=times,
        T=T,
        alpha=ALPHA,
        description="hot wall at x = 0 (T = 1), other faces T = 0, T = 0 inside at t = 0",
    )
    print(f"field shape (time, x, y, z): {T.shape}")
    print(f"times: {times[0]:.1f} to {times[-1]:.1f} ({len(times)} snapshots)")
    print(f"minimum {T.min():.4f}, maximum {T.max():.4f} (maximum principle: both inside [0, 1])")
    interior = T[:, 1:-1, 1:-1, 1:-1].mean(axis=(1, 2, 3))
    print(f"mean interior temperature: t=0 {interior[0]:.4f}, t=0.5 {interior[5]:.4f}, t=1 {interior[-1]:.4f}")
    print(f"saved {OUT_PATH}")


if __name__ == "__main__":
    main()
