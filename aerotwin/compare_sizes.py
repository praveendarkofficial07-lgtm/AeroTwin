"""Day 3: train the 3D heat PINN with three network sizes and compare errors."""

import csv
import time

import torch

from models.pinn import PINN
from physics.heat import (
    exact_solution,
    heat_residual,
    sample_boundary,
    sample_initial,
    sample_interior,
)

DIM = 3
ALPHA = 0.1
EPOCHS = 5000
N_F, N_IC, N_BC = 4000, 500, 1000
CONFIGS = [("small", 32, 3), ("medium", 64, 4), ("large", 128, 4)]

device = (
    "cuda"
    if torch.cuda.is_available()
    else "mps"
    if torch.backends.mps.is_available()
    else "cpu"
)


def train(hidden, layers):
    torch.manual_seed(42)
    model = PINN(in_dim=DIM + 1, hidden=hidden, layers=layers).to(device)
    opt = torch.optim.Adam(model.parameters(), lr=1e-3)
    sched = torch.optim.lr_scheduler.StepLR(opt, step_size=1500, gamma=0.5)
    for _ in range(EPOCHS + 1):
        pts_f = sample_interior(N_F, DIM, device)
        pts_i = sample_initial(N_IC, DIM, device)
        pts_b = sample_boundary(N_BC, DIM, device)
        loss_pde = heat_residual(model, pts_f, ALPHA).pow(2).mean()
        loss_ic = (model(pts_i) - exact_solution(pts_i, ALPHA)).pow(2).mean()
        loss_bc = model(pts_b).pow(2).mean()
        loss = loss_pde + 10 * loss_ic + 10 * loss_bc
        opt.zero_grad()
        loss.backward()
        opt.step()
        sched.step()
    return model, loss_pde.item()


def evaluate(model):
    """Mean absolute error and relative L2 error on 20000 fresh random points."""
    torch.manual_seed(123)
    test = torch.rand(20000, DIM + 1, device=device)
    with torch.no_grad():
        ref = exact_solution(test, ALPHA)
        diff = model(test) - ref
    return diff.abs().mean().item(), (diff.norm() / ref.norm()).item()


def main():
    rows = []
    for name, hidden, layers in CONFIGS:
        start = time.time()
        model, pde = train(hidden, layers)
        seconds = time.time() - start
        mae, rel = evaluate(model)
        params = sum(p.numel() for p in model.parameters())
        rows.append((name, hidden, layers, params, pde, mae, rel, seconds))
        print(
            f"{name:6s} {hidden:3d}x{layers} | params {params:6d} | PDE {pde:.2e} "
            f"| mean abs err {mae:.2e} | rel L2 {rel:.2e} | {seconds:.0f}s"
        )

    with open("docs/network_size_results.csv", "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(
            ["name", "hidden", "layers", "params", "pde_loss", "mean_abs_err", "rel_l2", "seconds"]
        )
        writer.writerows(rows)
    print("saved docs/network_size_results.csv")


if __name__ == "__main__":
    main()
