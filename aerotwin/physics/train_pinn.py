"""Train the 3D heat PINN with our own physics loss (physics/loss.py) on fixed collocation points.

Same problem and size as the DeepXDE run (docs/pinn_deepxde.md): 4 hidden layers of 50
neurons, 5000 Adam iterations, learning rate 1e-3. The collocation points come from
outputs/collocation.npz (physics/collocation.py), the same 4000 / 1000 / 500 split.

Run from the project folder:
  python -m physics.train_pinn                      # seed 0, weights 1 / 10 / 10
  python -m physics.train_pinn --w-ic 1 --w-bc 1    # equal weights
  python -m physics.train_pinn --seed 1 --out outputs/pinn_seed1.pt --curve ""
"""

import argparse
import csv
import os
import re
import time

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import torch

from models.pinn import PINN
from physics.collocation import save as save_collocation
from physics.heat import exact_solution, heat_residual
from physics.loss import total_loss

ALPHA = 0.1
DIM = 3
HIDDEN, LAYERS = 50, 4
LOG_EVERY = 100
COLLOCATION_PATH = "outputs/collocation.npz"
DEEPXDE_RESULTS = "docs/pinn_deepxde_results.txt"

device = (
    "cuda"
    if torch.cuda.is_available()
    else "mps"
    if torch.backends.mps.is_available()
    else "cpu"
)


def load_collocation():
    """Interior, initial and boundary points as float32 tensors."""
    if not os.path.exists(COLLOCATION_PATH):
        save_collocation(COLLOCATION_PATH, method="sobol")
    data = np.load(COLLOCATION_PATH)

    def as_tensor(a):
        return torch.tensor(a, dtype=torch.float32, device=device)

    return as_tensor(data["interior"]), as_tensor(data["initial"]), as_tensor(data["boundary"])


def train(model, pts_f, pts_i, pts_b, epochs, weights):
    opt = torch.optim.Adam(model.parameters(), lr=1e-3)
    rows = []
    for it in range(epochs + 1):
        loss, terms = total_loss(model, pts_f, pts_i, pts_b, ALPHA, *weights)
        opt.zero_grad()
        loss.backward()
        opt.step()
        if it % LOG_EVERY == 0:
            rows.append((it, loss.item(), terms["pde"].item(), terms["ic"].item(), terms["bc"].item()))
            if it % 500 == 0:
                print(
                    f"{it:5d} | total {rows[-1][1]:.2e} | pde {rows[-1][2]:.2e} "
                    f"| ic {rows[-1][3]:.2e} | bc {rows[-1][4]:.2e}",
                    flush=True,
                )
    return rows


def evaluate(model):
    """Errors against the exact solution and PDE residual on 20,000 fresh random points."""
    torch.manual_seed(123)
    pts = torch.rand(20000, DIM + 1, device=device)
    with torch.no_grad():
        ref = exact_solution(pts, ALPHA)
        diff = model(pts) - ref
    res = torch.cat(
        [heat_residual(model, c, ALPHA).detach().abs().cpu() for c in torch.split(pts, 10000)]
    )
    return {
        "rel_l2": (diff.norm() / ref.norm()).item(),
        "mean_abs": diff.abs().mean().item(),
        "mean_res": res.mean().item(),
        "max_res": res.max().item(),
    }


def read_deepxde():
    """The DeepXDE numbers from docs/pinn_deepxde_results.txt, or None if they can't be read."""
    try:
        text = open(DEEPXDE_RESULTS).read()

        def grab(key):
            return float(re.search(key + r"\s*:\s*([0-9.eE+-]+)", text).group(1))

        return {
            "rel_l2": grab("relative L2 error") / 100,
            "mean_abs": grab("mean abs error"),
            "mean_res": grab(r"mean \|residual\|"),
            "max_res": grab(r"max \|residual\|"),
        }
    except Exception:
        return None


def print_comparison(mine, deepxde, seconds):
    print()
    print(f"{'':22s}{'this PINN':>12s}{'DeepXDE':>12s}")
    rows = [
        ("relative L2 error", "rel_l2", "{:.2%}"),
        ("mean abs error", "mean_abs", "{:.2e}"),
        ("mean |residual|", "mean_res", "{:.2e}"),
        ("max |residual|", "max_res", "{:.2e}"),
    ]
    for label, key, fmt in rows:
        other = fmt.format(deepxde[key]) if deepxde else "n/a"
        print(f"{label:22s}{fmt.format(mine[key]):>12s}{other:>12s}")
    print(f"{'training time':22s}{seconds:>11.0f}s")


def save_log(rows, path):
    with open(path, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["iteration", "total", "pde", "ic", "bc"])
        writer.writerows(rows)


def save_curve(rows, path):
    it = [r[0] for r in rows]
    plt.figure(figsize=(7, 4))
    for col, name in enumerate(["total", "pde", "ic", "bc"], start=1):
        plt.semilogy(it, [r[col] for r in rows], label=name)
    plt.xlabel("iteration")
    plt.ylabel("loss")
    plt.title("PINN training loss by term")
    plt.legend()
    plt.tight_layout()
    plt.savefig(path, dpi=150)
    plt.close()


def append_run(path, seed, weights, mine, seconds):
    new = not os.path.exists(path)
    with open(path, "a", newline="") as f:
        writer = csv.writer(f)
        if new:
            writer.writerow(["seed", "w_pde", "w_ic", "w_bc", "rel_l2", "mean_abs", "mean_res", "max_res", "seconds"])
        writer.writerow([seed, *weights, mine["rel_l2"], mine["mean_abs"], mine["mean_res"], mine["max_res"], round(seconds, 1)])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--epochs", type=int, default=5000)
    parser.add_argument("--w-pde", type=float, default=1.0)
    parser.add_argument("--w-ic", type=float, default=10.0)
    parser.add_argument("--w-bc", type=float, default=10.0)
    parser.add_argument("--out", default="outputs/pinn.pt")
    parser.add_argument("--curve", default="docs/pinn_loss_curve.png", help='loss curve image ("" to skip)')
    args = parser.parse_args()
    weights = (args.w_pde, args.w_ic, args.w_bc)

    os.makedirs("outputs", exist_ok=True)
    torch.manual_seed(args.seed)
    pts_f, pts_i, pts_b = load_collocation()
    print(f"device {device} | seed {args.seed} | weights pde/ic/bc = {weights}")
    print(f"collocation points: {len(pts_f)} interior, {len(pts_i)} initial, {len(pts_b)} boundary")

    model = PINN(in_dim=DIM + 1, hidden=HIDDEN, layers=LAYERS).to(device)
    start = time.time()
    rows = train(model, pts_f, pts_i, pts_b, args.epochs, weights)
    seconds = time.time() - start

    mine = evaluate(model)
    print_comparison(mine, read_deepxde(), seconds)
    print(f"\ntotal loss fell from {rows[0][1]:.2e} to {rows[-1][1]:.2e}")

    torch.save(
        {"state_dict": model.state_dict(), "hidden": HIDDEN, "layers": LAYERS, "alpha": ALPHA},
        args.out,
    )
    save_log(rows, os.path.splitext(args.out)[0] + "_losses.csv")
    append_run("outputs/pinn_runs.csv", args.seed, weights, mine, seconds)
    if args.curve:
        save_curve(rows, args.curve)
    print(f"saved {args.out}" + (f" and {args.curve}" if args.curve else ""))


if __name__ == "__main__":
    main()
