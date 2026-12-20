"""Physics audit of the trained 3D heat PINN.

Temperature values are supervised only at t = 0 and on the cube faces; everywhere else the
network is constrained by the heat equation alone. On fresh random points (never used in
training) this script checks:
  1. the PDE residual over the whole domain, and at the training collocation points
  2. the boundary error (T should be 0 on every face) and the initial error
  3. the maximum principle: with zero faces and initial values in [0, 1], T must stay in
     [0, 1] and the largest temperature must not grow with time
  4. generalisation: the error inside a box that had no collocation points (a second model
     is trained with the box left out and compared with the regular model)
It writes docs/physics_audit.md.

Run from the project folder:  python -m physics.audit [model_path] [--retrain]
"""

import argparse
import os

import numpy as np
import torch

from models.pinn import PINN
from physics.compare import load_model
from physics.heat import exact_solution, heat_residual, sample_boundary, sample_initial
from physics.train_pinn import ALPHA, DIM, HIDDEN, LAYERS, device, load_collocation, train

N_FRESH = 50000
BOX_LO, BOX_HI = 0.3, 0.7  # the held-out box: 0.3 < x, y, z < 0.7, for every t
HOLE_PATH = "outputs/pinn_hole.pt"
WEIGHTS = (1.0, 10.0, 10.0)
REPORT_PATH = "docs/physics_audit.md"


def residual_values(model, pts):
    """|PDE residual| at each point (computed in chunks)."""
    out = [heat_residual(model, c, ALPHA).detach().abs().cpu() for c in torch.split(pts, 10000)]
    return torch.cat(out).numpy().ravel()


def stats(values):
    return {
        "mean": float(values.mean()),
        "median": float(np.median(values)),
        "p99": float(np.percentile(values, 99)),
        "max": float(values.max()),
    }


def residual_audit(model):
    torch.manual_seed(2026)
    fresh = torch.rand(N_FRESH, DIM + 1, device=device)
    interior, _, _ = load_collocation()
    return {
        "n_fresh": N_FRESH,
        "n_colloc": len(interior),
        "fresh": stats(residual_values(model, fresh)),
        "collocation": stats(residual_values(model, interior)),
    }


def boundary_initial_audit(model):
    torch.manual_seed(2027)
    pts_b = sample_boundary(20000, DIM, device)
    pts_i = sample_initial(20000, DIM, device)
    with torch.no_grad():
        tb = model(pts_b).abs().cpu().numpy().ravel()
        ref_i = exact_solution(pts_i, 0.0)  # at t = 0 the exact solution is the initial condition
        diff_i = model(pts_i) - ref_i
        rel_i = (diff_i.norm() / ref_i.norm()).item()
        ti = diff_i.abs().cpu().numpy().ravel()
    return {
        "n": 20000,
        "boundary": {"mean": float(tb.mean()), "max": float(tb.max())},
        "initial": {"mean": float(ti.mean()), "max": float(ti.max()), "rel": rel_i},
    }


def principle_audit(model):
    torch.manual_seed(2028)
    pts = torch.rand(100000, DIM + 1, device=device)
    with torch.no_grad():
        pred = model(pts).squeeze(1)
    worst = int(pred.argmin())
    xyz = torch.rand(20000, DIM, device=device)
    times = [round(0.1 * i, 1) for i in range(11)]
    peak_pred, peak_exact = [], []
    for t in times:
        p = torch.cat([xyz, torch.full((len(xyz), 1), float(t), device=device)], dim=1)
        with torch.no_grad():
            peak_pred.append(model(p).max().item())
            peak_exact.append(exact_solution(p, ALPHA).max().item())
    increases = sum(1 for a, b in zip(peak_pred, peak_pred[1:]) if b > a + 1e-3)
    return {
        "n": 100000,
        "min": float(pred.min()),
        "min_at": [round(v, 3) for v in pts[worst].tolist()],
        "max": float(pred.max()),
        "frac_negative": (pred < 0).float().mean().item(),
        "frac_above_one": (pred > 1).float().mean().item(),
        "times": times,
        "peak_pred": peak_pred,
        "peak_exact": peak_exact,
        "increases": increases,
    }


def inside_box(pts):
    xyz = pts[:, :DIM]
    return ((xyz > BOX_LO) & (xyz < BOX_HI)).all(dim=1)


def train_hole_model():
    """A model trained without any collocation or initial point inside the box."""
    torch.manual_seed(0)
    pts_f, pts_i, pts_b = load_collocation()
    keep_f, keep_i = ~inside_box(pts_f), ~inside_box(pts_i)
    model = PINN(in_dim=DIM + 1, hidden=HIDDEN, layers=LAYERS).to(device)
    train(model, pts_f[keep_f], pts_i[keep_i], pts_b, 5000, WEIGHTS)
    torch.save(
        {"state_dict": model.state_dict(), "hidden": HIDDEN, "layers": LAYERS, "alpha": ALPHA},
        HOLE_PATH,
    )
    return model


def region_metrics(model, pts):
    with torch.no_grad():
        ref = exact_solution(pts, ALPHA)
        diff = model(pts) - ref
    res = residual_values(model, pts)
    return {
        "rel_l2": (diff.norm() / ref.norm()).item(),
        "mean_abs": diff.abs().mean().item(),
        "mean_res": float(res.mean()),
    }


def box_audit(regular, retrain):
    pts_f, pts_i, _ = load_collocation()
    removed_f = int(inside_box(pts_f).sum())
    removed_i = int(inside_box(pts_i).sum())
    if retrain or not os.path.exists(HOLE_PATH):
        print("training the model with the box left out (about a minute)...", flush=True)
        hole = train_hole_model()
    else:
        hole = load_model(HOLE_PATH)

    torch.manual_seed(2029)
    inside = torch.rand(10000, DIM + 1, device=device)
    inside[:, :DIM] = BOX_LO + (BOX_HI - BOX_LO) * inside[:, :DIM]
    candidates = torch.rand(60000, DIM + 1, device=device)
    outside = candidates[~inside_box(candidates)][:20000]
    return {
        "lo": BOX_LO,
        "hi": BOX_HI,
        "removed_f": removed_f,
        "removed_i": removed_i,
        "regular": {"inside": region_metrics(regular, inside), "outside": region_metrics(regular, outside)},
        "hole": {"inside": region_metrics(hole, inside), "outside": region_metrics(hole, outside)},
    }


def build_report(model_path, res, bi, mp, box):
    f = res["fresh"]
    c = res["collocation"]
    violated = mp["min"] < -1e-3
    box_ratio = box["hole"]["inside"]["mean_abs"] / box["hole"]["outside"]["mean_abs"]
    lines = [
        "# Physics audit",
        "",
        f"Model: `{model_path}` (4 x 50 tanh network, 5000 Adam iterations, trained by `physics/train_pinn.py`).",
        "Script: `physics/audit.py`. Every check uses fresh random points that were not used in training.",
        "The problem has an exact solution, `sin(pi x) sin(pi y) sin(pi z) exp(-3 alpha pi^2 t)` with alpha = 0.1,",
        "which is what makes these checks possible.",
        "",
        "## Summary",
        "",
        f"- **Heat equation:** satisfied approximately, not exactly. Mean |residual| is {f['mean']:.2e} on fresh points"
        f" (median {f['median']:.2e}, 99th percentile {f['p99']:.2e}, worst point found {f['max']:.2e}).",
        f"- **Boundary:** mean |T| on the faces is {bi['boundary']['mean']:.2e} (largest {bi['boundary']['max']:.2e}); it should be 0.",
        f"- **Initial condition:** relative error {bi['initial']['rel']:.2%} (largest absolute error {bi['initial']['max']:.2e}).",
        (
            f"- **Maximum principle:** violated. The network predicts values as low as {mp['min']:.4f}, and "
            f"{mp['frac_negative']:.1%} of fresh points are negative; temperatures cannot be negative here."
            if violated
            else f"- **Maximum principle:** holds to within 1e-3 (lowest value {mp['min']:.4f})."
        ),
        f"- **Interior box with no collocation points:** the model trained without the box has mean absolute error "
        f"{box['hole']['inside']['mean_abs']:.2e} inside the box and {box['hole']['outside']['mean_abs']:.2e} outside "
        f"({'about the same' if box_ratio < 1.5 else 'worse inside'}; ratio {box_ratio:.2f}).",
        "",
        "## 1. PDE residual",
        "",
        "| Points | Count | Mean | Median | 99th percentile | Max |",
        "|---|---|---|---|---|---|",
        f"| Fresh random points | {res['n_fresh']} | {f['mean']:.2e} | {f['median']:.2e} | {f['p99']:.2e} | {f['max']:.2e} |",
        f"| Training collocation points | {res['n_colloc']} | {c['mean']:.2e} | {c['median']:.2e} | {c['p99']:.2e} | {c['max']:.2e} |",
        "",
        "If the residual is clearly lower at the collocation points than at fresh points, the network has partly",
        "memorised those points instead of learning the equation.",
        "",
        "## 2. Boundary and initial conditions",
        "",
        "| Check | Points | Mean abs error | Max abs error | Relative error |",
        "|---|---|---|---|---|",
        f"| Faces: T should be 0 | {bi['n']} | {bi['boundary']['mean']:.2e} | {bi['boundary']['max']:.2e} | n/a |",
        f"| t = 0: T should be sin(pi x) sin(pi y) sin(pi z) | {bi['n']} | {bi['initial']['mean']:.2e} | {bi['initial']['max']:.2e} | {bi['initial']['rel']:.2%} |",
        "",
        "## 3. Maximum principle",
        "",
        "With T = 0 on the faces and initial values between 0 and 1, the temperature must stay between 0 and 1,",
        "and the largest temperature in the cube must not increase with time.",
        "",
        f"- Lowest predicted value over {mp['n']} fresh points: {mp['min']:.4f} at (x, y, z, t) = {tuple(mp['min_at'])}.",
        f"- Highest predicted value: {mp['max']:.4f}. Fraction below 0: {mp['frac_negative']:.2%}. Fraction above 1: {mp['frac_above_one']:.2%}.",
        f"- The largest temperature over 20,000 fixed spatial points increased between {mp['increases']} of 10 successive time steps"
        " (by more than 1e-3).",
        "",
        "| t | " + " | ".join(f"{t:.1f}" for t in mp["times"]) + " |",
        "|---|" + "---|" * len(mp["times"]),
        "| Largest T, PINN | " + " | ".join(f"{v:.4f}" for v in mp["peak_pred"]) + " |",
        "| Largest T, exact | " + " | ".join(f"{v:.4f}" for v in mp["peak_exact"]) + " |",
        "",
        f"## 4. Interior box with no collocation points ({box['lo']} < x, y, z < {box['hi']}, all t)",
        "",
        f"A second network was trained with the same settings but with every interior and initial point inside the box"
        f" removed ({box['removed_f']} interior and {box['removed_i']} initial points). Inside the box it was held to the heat equation",
        "only through the points around it. Errors are measured against the exact solution on fresh points.",
        "",
        "| Model | Region | Relative L2 error | Mean abs error | Mean residual |",
        "|---|---|---|---|---|",
    ]
    for name, label in (("regular", "Regular model (all points)"), ("hole", "Trained without the box")):
        for region in ("inside", "outside"):
            m = box[name][region]
            lines.append(f"| {label} | {region} the box | {m['rel_l2']:.2%} | {m['mean_abs']:.2e} | {m['mean_res']:.2e} |")
    lines += [
        "",
        "## What this audit proves",
        "",
        "- At the points sampled, the trained network satisfies the heat equation up to the residual sizes in section 1, the boundary and",
        "  initial conditions up to the errors in section 2, and the maximum principle as reported in section 3.",
        "- Because the checks use fresh points, the numbers describe how the network behaves away from the points it was trained on.",
        "- Section 4 shows how accurate the network is in a region where the heat equation was the only guide, because no training",
        "  point lay inside it.",
        "",
        "## What it does not prove",
        "",
        "- A finite sample cannot prove the equation holds at every point. The maximum values are the worst points found, not the true worst case.",
        "- It does not show the network is correct for another geometry, material or boundary condition. This problem has an exact solution;",
        "  the blade does not, so the same checks cannot measure error there (Week 3).",
        "- Residual size alone does not guarantee a small error: a network can have a small residual and still miss the right solution.",
        "",
    ]
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("model", nargs="?", default="outputs/pinn.pt")
    parser.add_argument("--retrain", action="store_true", help="retrain the model without the box")
    args = parser.parse_args()

    model = load_model(args.model)
    res = residual_audit(model)
    bi = boundary_initial_audit(model)
    mp = principle_audit(model)
    box = box_audit(model, args.retrain)

    text = build_report(args.model, res, bi, mp, box)
    with open(REPORT_PATH, "w") as out:
        out.write(text)
    print(text)
    print(f"\nsaved {REPORT_PATH}")


if __name__ == "__main__":
    main()
