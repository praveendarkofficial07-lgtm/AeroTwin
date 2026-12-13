"""Generate synthetic sensor readings from the finite difference solver.

Sensors sit at fixed random interior points of the unit cube. Each sensor is read
at the solver's saved time steps and Gaussian noise is added. The output is a CSV
for the inverse problem in Week 3 (the solver acts as the "real" system).
"""

import csv

import numpy as np

from data.fd_solver import exact_solution_3d, solve_heat_3d

ALPHA = 0.1
GRID_N = 33
T_END = 1.0
N_SENSORS = 20
NOISE_STD = 1e-3  # absolute noise on temperature
SEED = 42
OUT_PATH = "data/sensors.csv"


def trilinear(T, x_grid, pts):
    """Interpolate the 3D field T at arbitrary points (shape (m, 3))."""
    n = len(x_grid)
    dx = x_grid[1] - x_grid[0]
    idx = pts / dx
    i0 = np.clip(np.floor(idx).astype(int), 0, n - 2)
    f = idx - i0
    out = np.zeros(len(pts))
    for dx_ in (0, 1):
        for dy_ in (0, 1):
            for dz_ in (0, 1):
                w = (
                    (f[:, 0] if dx_ else 1 - f[:, 0])
                    * (f[:, 1] if dy_ else 1 - f[:, 1])
                    * (f[:, 2] if dz_ else 1 - f[:, 2])
                )
                out += w * T[i0[:, 0] + dx_, i0[:, 1] + dy_, i0[:, 2] + dz_]
    return out


def main():
    rng = np.random.default_rng(SEED)
    sensors = rng.uniform(0.1, 0.9, size=(N_SENSORS, 3))

    x, snaps = solve_heat_3d(alpha=ALPHA, n=GRID_N, t_end=T_END, save_every=68)

    rows = []
    for t, T in snaps[1:]:  # skip t = 0, which is the known initial condition
        true = trilinear(T, x, sensors)
        noisy = true + rng.normal(0.0, NOISE_STD, size=N_SENSORS)
        for (sx, sy, sz), tv, nv in zip(sensors, true, noisy):
            rows.append((sx, sy, sz, t, tv, nv))

    with open(OUT_PATH, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["x", "y", "z", "t", "T_true", "T_noisy"])
        writer.writerows(rows)

    data = np.array(rows)
    exact = exact_solution_3d(data[:, 0], data[:, 1], data[:, 2], data[:, 3], ALPHA)
    print(f"sensors: {N_SENSORS}, time steps: {len(snaps) - 1}, readings: {len(rows)}")
    print(f"time range: {data[:, 3].min():.2f} to {data[:, 3].max():.2f}")
    print(f"temperature range: {data[:, 4].min():.4f} to {data[:, 4].max():.4f}")
    print(f"noise std: {NOISE_STD}")
    print(f"solver vs exact at sensors, max abs diff: {np.abs(data[:, 4] - exact).max():.2e}")
    print(f"saved {OUT_PATH}")


if __name__ == "__main__":
    main()