"""Inverse 3D heat PINN solver with trainable thermal diffusivity (alpha).

Parameterizes log_alpha as a trainable nn.Parameter so alpha = exp(log_alpha)
remains strictly positive throughout training.

Run from the project root:
    python -m ml.inverse
"""

import math
import torch
import torch.nn as nn

from models.pinn import PINN
from physics.heat import exact_solution, heat_residual, sample_boundary, sample_initial
from physics.train_pinn import DIM, HIDDEN, LAYERS, device


class InverseHeatPINN(nn.Module):
    """PINN wrapper holding both the temperature network and trainable log_alpha."""

    def __init__(self, init_alpha: float = 0.02, hidden: int = HIDDEN, layers: int = LAYERS):
        super().__init__()
        if init_alpha <= 0:
            raise ValueError(f"init_alpha must be positive, got {init_alpha}")
        self.net = PINN(in_dim=DIM + 1, hidden=hidden, layers=layers)
        self.log_alpha = nn.Parameter(torch.tensor(math.log(init_alpha), dtype=torch.float32))

    @property
    def alpha(self) -> torch.Tensor:
        return torch.exp(self.log_alpha)

    def forward(self, pts: torch.Tensor) -> torch.Tensor:
        return self.net(pts)


def make_clean_synthetic_sensors(
    true_alpha: float = 0.05,
    n_sensors: int = 20,
    n_times: int = 11,
    seed: int = 42,
    dev=device,
):
    """Generate clean (x, y, z, t) sensor points and exact temperatures."""
    g = torch.Generator(device="cpu").manual_seed(seed)
    xyz = 0.1 + 0.8 * torch.rand(n_sensors, DIM, generator=g)
    times = torch.linspace(0.0, 1.0, n_times)

    pts = torch.cat(
        [
            xyz.repeat_interleave(n_times, dim=0),
            times.repeat(n_sensors).unsqueeze(1),
        ],
        dim=1,
    ).to(dev)
    with torch.no_grad():
        temps = exact_solution(pts, true_alpha)
    return pts, temps


def train_inverse(
    sensor_pts: torch.Tensor,
    sensor_temps: torch.Tensor,
    init_alpha: float = 0.02,
    steps: int = 3000,
    lr_net: float = 1e-3,
    lr_alpha: float = 5e-3,
    w_pde: float = 1.0,
    w_ic: float = 10.0,
    w_bc: float = 10.0,
    w_data: float = 50.0,
    n_colloc: int = 2000,
    n_ic: int = 500,
    n_bc: int = 500,
    seed: int = 0,
    log_every: int = 500,
    dev=device,
):
    """Train the inverse PINN to recover alpha from sensor readings.

    Returns (model, history) where history is a list of [step, alpha_value].
    """
    torch.manual_seed(seed)
    model = InverseHeatPINN(init_alpha=init_alpha).to(dev)

    optimizer = torch.optim.Adam(
        [
            {"params": model.net.parameters(), "lr": lr_net},
            {"params": [model.log_alpha], "lr": lr_alpha},
        ]
    )

    sensor_pts = sensor_pts.to(dev)
    sensor_temps = sensor_temps.to(dev)
    pts_f = torch.rand(n_colloc, DIM + 1, device=dev)
    pts_i = sample_initial(n_ic, DIM, dev)
    pts_b = sample_boundary(n_bc, DIM, dev)
    t_init = exact_solution(pts_i, 0.0)

    history = [[0, float(model.alpha.item())]]

    for step in range(1, steps + 1):
        optimizer.zero_grad()

        res = heat_residual(model.net, pts_f, model.alpha)
        loss_pde = torch.mean(res ** 2)
        loss_ic = torch.mean((model(pts_i) - t_init) ** 2)
        loss_bc = torch.mean(model(pts_b) ** 2)
        loss_data = torch.mean((model(sensor_pts) - sensor_temps) ** 2)

        loss = w_pde * loss_pde + w_ic * loss_ic + w_bc * loss_bc + w_data * loss_data
        loss.backward()
        optimizer.step()

        if step % log_every == 0 or step == steps:
            a_val = float(model.alpha.item())
            history.append([step, a_val])
            print(
                f"step {step:4d} | loss={loss.item():.3e} "
                f"(pde={loss_pde.item():.2e}, data={loss_data.item():.2e}) | alpha={a_val:.5f}"
            )

    return model, history


if __name__ == "__main__":
    TRUE_ALPHA = 0.05
    pts, temps = make_clean_synthetic_sensors(true_alpha=TRUE_ALPHA)
    for start in (0.02, 0.2):
        print(f"\n--- Starting from init_alpha={start} (true={TRUE_ALPHA}) ---")
        _, hist = train_inverse(pts, temps, init_alpha=start, steps=3000)
        final_a = hist[-1][1]
        rel_err = abs(final_a - TRUE_ALPHA) / TRUE_ALPHA
        print(f"Recovered alpha={final_a:.5f} (rel err={rel_err:.2%})")


def run_on_sensor_data(
    npz_path: str = "data/inverse_alpha0p05_noise0.npz",
    train_frac: float = 0.75,
    inits=(0.02, 0.2),
    steps: int = 4000,
    lr_net: float = 1e-3,
    lr_alpha: float = 3e-3,
    w_pde: float = 5.0,
    w_data: float = 50.0,
    report_path: str = "docs/inverse_results.md",
):
    """Run inverse training on sensor data split by sensor ID and write a report."""
    import os
    import numpy as np

    # Prefer repo's load_sensors() / split_by_sensor() if available
    try:
        from data.sensors import load_sensors, split_by_sensor  # type: ignore

        sensors = load_sensors()
        train_s, test_s = split_by_sensor(sensors, train_frac=train_frac)
        tr_pts = torch.tensor(train_s["pts"], dtype=torch.float32)
        tr_temps = torch.tensor(train_s["temps"], dtype=torch.float32).view(-1, 1)
        te_pts = torch.tensor(test_s["pts"], dtype=torch.float32)
        te_temps = torch.tensor(test_s["temps"], dtype=torch.float32).view(-1, 1)
        true_alpha = float(sensors.get("true_alpha", 0.05))
        source_label = "load_sensors() + split_by_sensor()"
    except Exception:
        d = np.load(npz_path)
        pts_all = d["pts"]  # (n_sensors * n_times, 4)
        temps_all = d["temps"].reshape(-1, 1)
        true_alpha = float(d["true_alpha"])
        n_sensors = d["xyz"].shape[0]
        n_times = d["times"].shape[0]
        n_train = max(1, int(round(n_sensors * train_frac)))

        pts_3d = pts_all.reshape(n_sensors, n_times, 4)
        temps_3d = temps_all.reshape(n_sensors, n_times, 1)

        tr_pts = torch.tensor(pts_3d[:n_train].reshape(-1, 4), dtype=torch.float32)
        tr_temps = torch.tensor(temps_3d[:n_train].reshape(-1, 1), dtype=torch.float32)
        te_pts = torch.tensor(pts_3d[n_train:].reshape(-1, 4), dtype=torch.float32)
        te_temps = torch.tensor(temps_3d[n_train:].reshape(-1, 1), dtype=torch.float32)
        source_label = f"`{npz_path}` (train={n_train} sensors, held-out={n_sensors - n_train} sensors)"

    rows = []
    histories = {}
    for init_a in inits:
        print(f"\n=== Sensor-data inverse run: init_alpha={init_a} ===")
        model, hist = train_inverse(
            tr_pts,
            tr_temps,
            init_alpha=init_a,
            steps=steps,
            lr_net=lr_net,
            lr_alpha=lr_alpha,
            w_pde=w_pde,
            w_data=w_data,
            log_every=1000,
        )
        with torch.no_grad():
            pred_te = model(te_pts.to(device)).cpu()
            heldout_mae = float(torch.mean(torch.abs(pred_te - te_temps)).item())
            heldout_rel = float((torch.norm(pred_te - te_temps) / torch.norm(te_temps)).item())
        final_a = hist[-1][1]
        alpha_err = abs(final_a - true_alpha) / true_alpha
        rows.append((init_a, final_a, alpha_err, heldout_mae, heldout_rel))
        histories[init_a] = hist

    os.makedirs(os.path.dirname(report_path) or ".", exist_ok=True)
    lines = [
        "# Inverse Problem Results (Sensor Data)",
        "",
        f"Data source: {source_label}",
        f"True alpha: `{true_alpha}` | Steps: `{steps}` | `lr_net={lr_net}`, `lr_alpha={lr_alpha}`, `w_pde={w_pde}`, `w_data={w_data}`",
        "",
        "## Summary",
        "",
        "| Init alpha | Recovered alpha | Alpha rel. error | Held-out MAE | Held-out rel. L2 |",
        "| :---: | :---: | :---: | :---: | :---: |",
    ]
    for init_a, final_a, alpha_err, mae, rel in rows:
        lines.append(f"| {init_a:.2f} | {final_a:.5f} | {alpha_err:.2%} | {mae:.4e} | {rel:.2%} |")

    lines.append("")
    lines.append("## Alpha vs. Training Step")
    lines.append("")
    for init_a, hist in histories.items():
        lines.append(f"### Start: `init_alpha = {init_a}`")
        lines.append("| Step | Alpha |")
        lines.append("| :---: | :---: |")
        for step, a_val in hist:
            lines.append(f"| {step} | {a_val:.5f} |")
        lines.append("")

    with open(report_path, "w") as f:
        f.write("\n".join(lines))
    print(f"\nWrote {report_path}")
    return rows, histories


def export_inverse_json(
    npz_path: str = "data/inverse_alpha0p05_noise0.npz",
    out_path: str = "dashboard/public/inverse_result.json",
    init_alpha: float = 0.02,
    steps: int = 4000,
    lr_net: float = 1e-3,
    lr_alpha: float = 3e-3,
    w_pde: float = 5.0,
    w_data: float = 50.0,
):
    """Train the inverse PINN and export alpha convergence history to JSON for the dashboard."""
    import json
    import os
    import numpy as np

    d = np.load(npz_path)
    pts = torch.tensor(d["pts"], dtype=torch.float32)
    temps = torch.tensor(d["temps"].reshape(-1, 1), dtype=torch.float32)
    true_alpha = float(d["true_alpha"])

    model, hist = train_inverse(
        pts,
        temps,
        init_alpha=init_alpha,
        steps=steps,
        lr_net=lr_net,
        lr_alpha=lr_alpha,
        w_pde=w_pde,
        w_data=w_data,
        log_every=500,
    )
    final_alpha = float(model.alpha.item())
    payload = {
        "source": npz_path,
        "alpha_true": round(true_alpha, 6),
        "alpha_final": round(final_alpha, 6),
        "init_alpha": init_alpha,
        "rel_error_pct": round(abs(final_alpha - true_alpha) / true_alpha * 100.0, 2),
        "steps": steps,
        "history": [[int(s), round(float(a), 6)] for s, a in hist],
    }

    os.makedirs(os.path.dirname(out_path) or ".", exist_ok=True)
    with open(out_path, "w") as f:
        json.dump(payload, f, indent=2)
    print(f"Exported {out_path} | true={true_alpha:.5f} | final={final_alpha:.5f} | err={payload['rel_error_pct']}%")
    return payload
