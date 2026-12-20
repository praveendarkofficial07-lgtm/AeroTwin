"""Compare the trained PINN with the finite difference solution.

For t = 0.1, 0.5 and 1.0 it plots, on the three mid-planes of the cube (x = 0.5, y = 0.5,
z = 0.5), the absolute error |PINN - FD| and the PINN's PDE residual, and prints where the
error is largest.

Run from the project folder (after physics/train_pinn.py):
  python -m physics.compare [path_to_model]
"""

import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import torch

from data.fd_solver import exact_solution_3d, solve_heat_3d
from models.pinn import PINN
from physics.heat import heat_residual

ALPHA = 0.1
GRID_N = 33
TIMES = [0.1, 0.5, 1.0]
SLICES = [("x", 0), ("y", 1), ("z", 2)]

device = (
    "cuda"
    if torch.cuda.is_available()
    else "mps"
    if torch.backends.mps.is_available()
    else "cpu"
)


def load_model(path):
    ckpt = torch.load(path, map_location=device)
    if "state_dict" in ckpt:
        hidden, layers, state = ckpt["hidden"], ckpt["layers"], ckpt["state_dict"]
    else:  # a plain state dict from train_heat.py (64 x 4)
        hidden, layers, state = 64, 4, ckpt
    model = PINN(in_dim=4, hidden=hidden, layers=layers).to(device)
    model.load_state_dict(state)
    model.eval()
    return model


def grid_points(x, t):
    """Every grid point at time t as rows of [x, y, z, t]."""
    X, Y, Z = np.meshgrid(x, x, x, indexing="ij")
    T = np.full_like(X, t)
    return np.stack([X, Y, Z, T], axis=-1).reshape(-1, 4).astype(np.float32)


def predict(model, pts):
    with torch.no_grad():
        out = model(torch.tensor(pts, device=device))
    return out.cpu().numpy().reshape(GRID_N, GRID_N, GRID_N)


def residual(model, pts):
    """|PDE residual| at every grid point (computed in chunks)."""
    chunks = []
    for chunk in np.array_split(pts, 4):
        r = heat_residual(model, torch.tensor(chunk, device=device), ALPHA)
        chunks.append(r.detach().abs().cpu().numpy().ravel())
    return np.concatenate(chunks).reshape(GRID_N, GRID_N, GRID_N)


def fd_field(t):
    """Finite difference solution at time t (the solver ends exactly at t_end)."""
    x, snaps = solve_heat_3d(alpha=ALPHA, n=GRID_N, t_end=t)
    return x, snaps[-1][1]


def mid_plane(arr, axis):
    return np.take(arr, GRID_N // 2, axis=axis)


def draw(maps, title, path):
    """One figure: rows are the three mid-planes, columns are the three times."""
    vmax = max(mid_plane(a, ax).max() for a in maps.values() for _, ax in SLICES)
    fig, axes = plt.subplots(3, 3, figsize=(11, 10), constrained_layout=True)
    im = None
    for r, (name, ax_i) in enumerate(SLICES):
        others = [n for n, _ in SLICES if n != name]
        for c, t in enumerate(TIMES):
            im = axes[r, c].imshow(
                mid_plane(maps[t], ax_i).T,
                origin="lower",
                extent=(0, 1, 0, 1),
                cmap="inferno",
                vmin=0,
                vmax=vmax,
            )
            axes[r, c].set_title(f"{name} = 0.5, t = {t}")
            axes[r, c].set_xlabel(others[0])
            axes[r, c].set_ylabel(others[1])
    fig.colorbar(im, ax=axes, shrink=0.8)
    fig.suptitle(title)
    fig.savefig(path, dpi=130)
    plt.close(fig)


def describe(t, x, pred, fd, res):
    err = np.abs(pred - fd)
    X, Y, Z = np.meshgrid(x, x, x, indexing="ij")
    fd_vs_exact = np.abs(fd - exact_solution_3d(X, Y, Z, t, ALPHA)).max()
    i, j, k = np.unravel_index(err.argmax(), err.shape)
    ri, rj, rk = np.unravel_index(res.argmax(), res.shape)
    rel = np.linalg.norm(pred - fd) / np.linalg.norm(fd)
    print(f"t = {t}")
    print(f"  error vs FD: mean {err.mean():.2e}, max {err.max():.2e} at (x, y, z) = "
          f"({x[i]:.2f}, {x[j]:.2f}, {x[k]:.2f}), relative L2 {rel:.2%}")
    print(f"  PDE residual: mean {res.mean():.2e}, max {res.max():.2e} at "
          f"({x[ri]:.2f}, {x[rj]:.2f}, {x[rk]:.2f})")
    print(f"  FD solver vs exact solution: max {fd_vs_exact:.1e} (so the FD field is a fair reference)")


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "outputs/pinn.pt"
    model = load_model(path)
    errors, residuals = {}, {}
    for t in TIMES:
        x, fd = fd_field(t)
        pts = grid_points(x, t)
        pred = predict(model, pts)
        res = residual(model, pts)
        errors[t] = np.abs(pred - fd)
        residuals[t] = res
        describe(t, x, pred, fd, res)
    draw(errors, "Absolute error |PINN - FD|", "docs/fig_errors.png")
    draw(residuals, "Absolute PDE residual of the PINN", "docs/fig_residuals.png")
    print("saved docs/fig_errors.png and docs/fig_residuals.png")


if __name__ == "__main__":
    main()
