"""Generate synthetic sensor datasets with hidden thermal diffusivity (alpha).

Creates data/inverse_alpha<A>_noise<N>.npz for alpha in (0.03, 0.05, 0.08)
and noise levels in (0, 2, 5) percent of the clean temperature std.

ground-truth `true_alpha` is stored in the file for scoring/evaluation only.

Run from the project root:
    python -m data.make_inverse_data
"""

import os
import numpy as np
import torch

from physics.heat import exact_solution

ALPHAS = (0.03, 0.05, 0.08)
NOISE_PERCENTS = (0, 2, 5)
N_SENSORS = 20
N_TIMES = 11
OUT_DIR = "data"


def make_dataset(
    true_alpha: float,
    noise_pct: float = 0.0,
    n_sensors: int = N_SENSORS,
    n_times: int = N_TIMES,
    seed: int = 42,
):
    rng = np.random.default_rng(seed)
    xyz = 0.1 + 0.8 * rng.random((n_sensors, 3)).astype(np.float32)
    times = np.linspace(0.0, 1.0, n_times, dtype=np.float32)

    pts_xyz = np.repeat(xyz, n_times, axis=0)
    pts_t = np.tile(times, n_sensors)[:, None]
    pts = np.concatenate([pts_xyz, pts_t], axis=1)

    with torch.no_grad():
        clean = exact_solution(torch.from_numpy(pts), true_alpha).numpy().ravel()

    clean_std = float(np.std(clean))
    noise_std = (noise_pct / 100.0) * clean_std
    noise = rng.normal(0.0, noise_std, size=clean.shape).astype(np.float32) if noise_std > 0 else np.zeros_like(clean)
    measured = clean + noise

    return {
        "xyz": xyz,
        "times": times,
        "pts": pts,
        "temps_clean": clean,
        "temps": measured,
        "noise_pct": np.float32(noise_pct),
        "noise_std_target": np.float32(noise_std),
        "true_alpha": np.float32(true_alpha),  # scoring only
    }


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    for alpha in ALPHAS:
        for noise_pct in NOISE_PERCENTS:
            ds = make_dataset(alpha, noise_pct=noise_pct)
            a_tag = str(alpha).replace(".", "p")
            path = os.path.join(OUT_DIR, f"inverse_alpha{a_tag}_noise{noise_pct}.npz")
            np.savez(path, **ds)
            actual_std = float(np.std(ds["temps"] - ds["temps_clean"]))
            print(f"Saved {path} | target_std={ds['noise_std_target']:.6f} | actual_std={actual_std:.6f}")


if __name__ == "__main__":
    main()
