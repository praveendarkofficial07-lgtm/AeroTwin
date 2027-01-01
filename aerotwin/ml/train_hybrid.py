"""Hybrid forward PINN training: physics loss + sparse sensor readings.

Usage:
    python -m ml.train_hybrid --sensors 0
    python -m ml.train_hybrid --sensors 5
    python -m ml.train_hybrid --sensors 20
"""

import argparse
import numpy as np
import torch

from ml.inverse import train_inverse


def run_hybrid(n_sensors: int = 5, steps: int = 2000):
    d = np.load("data/inverse_alpha0p05_noise0.npz")
    n_all = d["xyz"].shape[0]
    n_times = d["times"].shape[0]

    if n_sensors > 0:
        pts_3d = d["pts"].reshape(n_all, n_times, 4)[:n_sensors]
        temps_3d = d["temps"].reshape(n_all, n_times, 1)[:n_sensors]
        pts = torch.tensor(pts_3d.reshape(-1, 4), dtype=torch.float32)
        temps = torch.tensor(temps_3d.reshape(-1, 1), dtype=torch.float32)
        w_data = 50.0
    else:
        pts = torch.zeros((1, 4), dtype=torch.float32)
        temps = torch.zeros((1, 1), dtype=torch.float32)
        w_data = 0.0

    model, _ = train_inverse(
        pts,
        temps,
        init_alpha=0.05,
        steps=steps,
        lr_net=1e-3,
        lr_alpha=0.0,
        w_pde=5.0,
        w_data=w_data,
        log_every=steps,
    )

    device = next(model.parameters()).device
    all_pts = torch.tensor(d["pts"], dtype=torch.float32, device=device)
    all_temps = torch.tensor(d["temps"].reshape(-1, 1), dtype=torch.float32, device=device)
    with torch.no_grad():
        pred = model(all_pts)
        rel_l2 = torch.norm(pred - all_temps) / torch.norm(all_temps)
    print(f"Hybrid forward | sensors={n_sensors:2d} | rel_L2={rel_l2.item():.2%}")
    return float(rel_l2.item())


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--sensors", type=int, default=5, choices=[0, 5, 20])
    parser.add_argument("--steps", type=int, default=2000)
    args = parser.parse_args()
    run_hybrid(n_sensors=args.sensors, steps=args.steps)
