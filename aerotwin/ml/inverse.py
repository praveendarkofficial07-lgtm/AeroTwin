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
