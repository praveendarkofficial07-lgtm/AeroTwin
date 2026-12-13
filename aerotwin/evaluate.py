"""Evaluate the trained 3D heat PINN: error metrics, physics residual, plots.

Run after train_heat.py (needs models/pinn_3d.pt and docs/training_history_3d.csv).
"""

import csv
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import torch

from models.pinn import PINN
from physics.heat import exact_solution, heat_residual

DIM = 3
ALPHA = 0.1
N_TEST = 20000

device = (
    "cuda"
    if torch.cuda.is_available()
    else "mps"
    if torch.backends.mps.is_available()
    else "cpu"
)


def load_model():
    model = PINN(in_dim=DIM + 1).to(device)
    state = torch.load(f"models/pinn_{DIM}d.pt", map_location=device)
    model.load_state_dict(state)
    model.eval()
    return model


def compute_metrics(model):
    """Errors against the exact solution and the PDE residual on fresh points."""
    torch.manual_seed(123)
    pts = torch.rand(N_TEST, DIM + 1, device=device)
    with torch.no_grad():
        ref = exact_solution(pts, ALPHA)
        diff = model(pts) - ref
    residual = heat_residual(model, pts, ALPHA).detach()
    metrics = {
        "mean_abs_error": diff.abs().mean().item(),
        "max_abs_error": diff.abs().max().item(),
        "relative_l2_error": (diff.norm() / ref.norm()).item(),
        "mean_abs_pde_residual": residual.abs().mean().item(),
        "max_abs_pde_residual": residual.abs().max().item(),
    }
    return metrics, pts.cpu().numpy(), diff.abs().cpu().numpy().ravel()


def plot_curves(pts, abs_err):
    """Left: training loss curves. Right: mean error in each time bin."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4))

    path = f"docs/training_history_{DIM}d.csv"
    if os.path.exists(path):
        with open(path) as f:
            rows = list(csv.DictReader(f))
        epochs = [float(r["epoch"]) for r in rows]
        ax1.semilogy(epochs, [float(r["loss"]) for r in rows], label="total loss")
        ax1.semilogy(epochs, [float(r["pde"]) for r in rows], label="PDE residual loss")
        ax1.semilogy(epochs, [float(r["mean_abs_err"]) for r in rows], label="mean abs error")
        ax1.set_xlabel("epoch")
        ax1.legend()
    else:
        ax1.text(0.5, 0.5, "run train_heat.py first", ha="center")
    ax1.set_title("Training curves")

    bins = np.linspace(0, 1, 11)
    which = np.digitize(pts[:, -1], bins) - 1
    centres = 0.5 * (bins[:-1] + bins[1:])
    mean_by_bin = [abs_err[which == i].mean() for i in range(10)]
    ax2.plot(centres, mean_by_bin, "o-")
    ax2.set_xlabel("time t")
    ax2.set_ylabel("mean abs error")
    ax2.set_title("Error over time")

    fig.tight_layout()
    fig.savefig("docs/eval_curves.png", dpi=150)
    plt.close(fig)


def plot_slice(model, t_val=0.5, z_val=0.5, n=60):
    """Compare PINN and exact solution on the plane z = 0.5 at time t = 0.5."""
    g = torch.linspace(0, 1, n, device=device)
    X, Y = torch.meshgrid(g, g, indexing="ij")
    pts = torch.stack(
        [X.ravel(), Y.ravel(), torch.full_like(X.ravel(), z_val), torch.full_like(X.ravel(), t_val)],
        dim=1,
    )
    with torch.no_grad():
        pred = model(pts).reshape(n, n).cpu().numpy()
        ref = exact_solution(pts, ALPHA).reshape(n, n).cpu().numpy()
    err = np.abs(pred - ref)

    fig, axes = plt.subplots(1, 3, figsize=(13, 4))
    for ax, field, title in zip(axes, (ref, pred, err), ("Exact", "PINN", "Absolute error")):
        im = ax.imshow(field.T, origin="lower", extent=(0, 1, 0, 1), cmap="inferno")
        ax.set_title(f"{title} (z={z_val}, t={t_val})")
        ax.set_xlabel("x")
        ax.set_ylabel("y")
        fig.colorbar(im, ax=ax, fraction=0.046)
    fig.tight_layout()
    fig.savefig("docs/eval_slice.png", dpi=150)
    plt.close(fig)


def main():
    model = load_model()
    metrics, pts, abs_err = compute_metrics(model)
    lines = [f"{k:24s} {v:.3e}" for k, v in metrics.items()]
    print(f"Evaluation on {N_TEST} fresh random points:")
    print("\n".join(lines))
    with open("docs/eval_metrics.txt", "w") as f:
        f.write("\n".join(lines) + "\n")
    plot_curves(pts, abs_err)
    plot_slice(model)
    print("saved docs/eval_metrics.txt, docs/eval_curves.png, docs/eval_slice.png")


if __name__ == "__main__":
    main()