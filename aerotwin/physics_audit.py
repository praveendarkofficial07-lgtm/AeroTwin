"""Physics audit for the trained 3D heat PINN.

Temperature values are supervised only at t = 0 (initial condition) and on the cube
faces (boundary condition). Everywhere else the model is constrained by the heat
equation alone, so this script checks, on fresh random points:
  1. the PDE residual, split by time and by distance to the nearest face
  2. the global heat balance: mean temperature over the cube against time
"""

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import torch

from models.pinn import PINN
from physics.heat import exact_solution, heat_residual

DIM = 3
ALPHA = 0.1
N_POINTS = 50000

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


def residuals(model):
    """|PDE residual| at N_POINTS fresh random points (computed in chunks)."""
    torch.manual_seed(7)
    pts = torch.rand(N_POINTS, DIM + 1, device=device)
    out = []
    for chunk in torch.split(pts, 10000):
        out.append(heat_residual(model, chunk, ALPHA).detach().abs().cpu())
    return pts.cpu().numpy(), torch.cat(out).numpy().ravel()


def binned(values, res, edges):
    idx = np.clip(np.digitize(values, edges) - 1, 0, len(edges) - 2)
    rows = []
    for i in range(len(edges) - 1):
        r = res[idx == i]
        rows.append((edges[i], edges[i + 1], r.mean(), r.max(), len(r)))
    return rows


def energy_audit(model):
    """Mean temperature over the cube at 11 times, PINN against exact (same points)."""
    torch.manual_seed(11)
    xyz = torch.rand(100000, DIM, device=device)
    rows = []
    for t_val in np.linspace(0, 1, 11):
        t_col = torch.full((len(xyz), 1), float(t_val), device=device)
        pts = torch.cat([xyz, t_col], dim=1)
        with torch.no_grad():
            pred = model(pts).mean().item()
            ref = exact_solution(pts, ALPHA).mean().item()
        rows.append((float(t_val), pred, ref))
    return rows


def format_rows(title, rows):
    lines = [title]
    for lo, hi, mean, mx, n in rows:
        lines.append(f"  {lo:.2f} to {hi:.2f}: mean {mean:.3e}  max {mx:.3e}  (n={n})")
    return lines


def make_plot(t_rows, d_rows, energy):
    fig, axes = plt.subplots(1, 3, figsize=(14, 4))

    t_mid = [0.5 * (r[0] + r[1]) for r in t_rows]
    axes[0].bar(t_mid, [r[2] for r in t_rows], width=0.15, label="mean")
    axes[0].plot(t_mid, [r[3] for r in t_rows], "ro-", label="max")
    axes[0].set_yscale("log")
    axes[0].set_xlabel("time t")
    axes[0].set_ylabel("|PDE residual|")
    axes[0].set_title("Residual by time")
    axes[0].legend()

    d_mid = [0.5 * (r[0] + r[1]) for r in d_rows]
    axes[1].bar(d_mid, [r[2] for r in d_rows], width=0.07, label="mean")
    axes[1].plot(d_mid, [r[3] for r in d_rows], "ro-", label="max")
    axes[1].set_yscale("log")
    axes[1].set_xlabel("distance to nearest face")
    axes[1].set_title("Residual by distance to boundary")
    axes[1].legend()

    axes[2].plot([e[0] for e in energy], [e[2] for e in energy], "k--", label="exact")
    axes[2].plot([e[0] for e in energy], [e[1] for e in energy], "o-", label="PINN")
    axes[2].set_xlabel("time t")
    axes[2].set_ylabel("mean temperature over the cube")
    axes[2].set_title("Global heat balance")
    axes[2].legend()

    fig.tight_layout()
    fig.savefig("docs/audit_residual.png", dpi=150)
    plt.close(fig)


def main():
    model = load_model()
    pts, res = residuals(model)

    t_rows = binned(pts[:, -1], res, np.linspace(0, 1, 6))
    dist = np.minimum(pts[:, :DIM], 1 - pts[:, :DIM]).min(axis=1)
    d_rows = binned(dist, res, np.linspace(0, 0.5, 6))

    lines = [f"Physics audit on {N_POINTS} fresh random points"]
    lines.append(
        f"|residual|: mean {res.mean():.3e}  median {np.median(res):.3e}  "
        f"99th percentile {np.percentile(res, 99):.3e}  max {res.max():.3e}"
    )
    lines += format_rows("By time:", t_rows)
    lines += format_rows("By distance to nearest face:", d_rows)

    lines.append("Ten worst points (x, y, z, t, |residual|):")
    for i in np.argsort(res)[-10:][::-1]:
        x, y, z, t = pts[i]
        lines.append(f"  {x:.3f} {y:.3f} {z:.3f} {t:.3f}  {res[i]:.3e}")

    energy = energy_audit(model)
    lines.append("Global heat balance (mean temperature over the cube):")
    for t_val, pred, ref in energy:
        lines.append(f"  t={t_val:.1f}  PINN {pred:.5f}  exact {ref:.5f}  relative diff {(pred - ref) / ref:+.2%}")

    make_plot(t_rows, d_rows, energy)
    text = "\n".join(lines)
    print(text)
    with open("docs/audit_report.txt", "w") as f:
        f.write(text + "\n")
    print("saved docs/audit_report.txt, docs/audit_residual.png")


if __name__ == "__main__":
    main()
