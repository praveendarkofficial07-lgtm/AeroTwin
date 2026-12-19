"""Export the trained PINN's predictions at the blade mesh vertices.

Reads dashboard/public/mesh_vertices.json (vertices scaled to the unit cube) and writes
dashboard/public/predictions.json for the viewer: values[time][vertex] at 11 times.

Usage:  python export_predictions.py [model_path]
"""

import json
import sys

import torch

from models.pinn import PINN
from physics.heat import exact_solution

DIM = 3
ALPHA = 0.1
MESH_PATH = "dashboard/public/mesh_vertices.json"
OUT_PATH = "dashboard/public/predictions.json"
TIMES = [round(0.1 * i, 1) for i in range(11)]

device = (
    "cuda"
    if torch.cuda.is_available()
    else "mps"
    if torch.backends.mps.is_available()
    else "cpu"
)


def main():
    model_path = sys.argv[1] if len(sys.argv) > 1 else f"models/pinn_{DIM}d.pt"
    mesh = json.load(open(MESH_PATH))
    verts = torch.tensor(mesh["vertices"], dtype=torch.float32, device=device)
    if len(verts) != mesh["vertex_count"]:
        raise SystemExit(f"mesh has {len(verts)} vertices, file says {mesh['vertex_count']}")

    model = PINN(in_dim=DIM + 1).to(device)
    model.load_state_dict(torch.load(model_path, map_location=device))
    model.eval()

    values = []
    abs_err_sum = 0.0
    abs_err_max = 0.0
    for t in TIMES:
        pts = torch.cat([verts, torch.full((len(verts), 1), t, device=device)], dim=1)
        with torch.no_grad():
            pred = model(pts).squeeze(1)
            ref = exact_solution(pts, ALPHA).squeeze(1)
        err = (pred - ref).abs()
        abs_err_sum += err.sum().item()
        abs_err_max = max(abs_err_max, err.max().item())
        row = [round(v, 6) for v in pred.cpu().tolist()]
        values.append(row)
        print(f"t={t:.1f}: min {min(row):+.4f}  max {max(row):+.4f}")

    out = {
        "description": "PINN predictions at the blade mesh vertices (unit-cube heat problem)",
        "model": model_path,
        "alpha": ALPHA,
        "times": TIMES,
        "vertex_count": len(verts),
        "values": values,
    }
    json.dump(out, open(OUT_PATH, "w"))
    n = len(verts) * len(TIMES)
    print(f"vertices: {len(verts)}, times: {len(TIMES)}")
    print(f"difference from the exact solution at these points: mean {abs_err_sum / n:.2e}, max {abs_err_max:.2e}")
    print(f"saved {OUT_PATH}")


if __name__ == "__main__":
    main()
