import math

import torch
from torch import nn

device = (
    "cuda"
    if torch.cuda.is_available()
    else "mps"
    if torch.backends.mps.is_available()
    else "cpu"
)

alpha = 0.1  # thermal diffusivity


class PINN(nn.Module):
    def __init__(self, in_dim=2, hidden=64, layers=4):
        super().__init__()
        mods = [nn.Linear(in_dim, hidden), nn.Tanh()]
        for _ in range(layers - 1):
            mods += [nn.Linear(hidden, hidden), nn.Tanh()]
        mods.append(nn.Linear(hidden, 1))
        self.net = nn.Sequential(*mods)

    def forward(self, xt):
        return self.net(xt)


def pde_residual(model, xt):
    """Residual of T_t - alpha * T_xx = 0, via autograd."""
    xt = xt.clone().requires_grad_(True)
    T = model(xt)
    g = torch.autograd.grad(T, xt, torch.ones_like(T), create_graph=True)[0]
    T_x, T_t = g[:, 0:1], g[:, 1:2]
    T_xx = torch.autograd.grad(T_x, xt, torch.ones_like(T_x), create_graph=True)[0][
        :, 0:1
    ]
    return T_t - alpha * T_xx


def exact(x, t):
    return torch.sin(math.pi * x) * torch.exp(-alpha * math.pi**2 * t)


model = PINN().to(device)
opt = torch.optim.Adam(model.parameters(), lr=1e-3)

for epoch in range(5001):
    # collocation points: where physics is enforced
    xt_f = torch.rand(2000, 2, device=device)
    # initial condition T(x,0) = sin(pi x)
    x0 = torch.rand(200, 1, device=device)
    xt_i = torch.cat([x0, torch.zeros_like(x0)], 1)
    # boundary condition T(0,t) = T(1,t) = 0
    t_b = torch.rand(200, 1, device=device)
    xt_b = torch.cat(
        [
            torch.cat([torch.zeros_like(t_b), t_b], 1),
            torch.cat([torch.ones_like(t_b), t_b], 1),
        ]
    )

    loss_pde = pde_residual(model, xt_f).pow(2).mean()
    loss_ic = (model(xt_i) - torch.sin(math.pi * x0)).pow(2).mean()
    loss_bc = model(xt_b).pow(2).mean()
    loss = loss_pde + 10 * loss_ic + 10 * loss_bc

    opt.zero_grad()
    loss.backward()
    opt.step()

    if epoch % 500 == 0:
        with torch.no_grad():
            xt_test = torch.rand(1000, 2, device=device)
            err = (
                (model(xt_test) - exact(xt_test[:, 0:1], xt_test[:, 1:2])).abs().mean()
            )
        print(
            f"{epoch:5d} | loss {loss.item():.2e} | PDE {loss_pde.item():.2e} | mean abs err {err.item():.2e}"
        )
import matplotlib.pyplot as plt

torch.save(model.state_dict(), "models/pinn_1d.pt")

x = torch.linspace(0, 1, 200, device=device).reshape(-1, 1)
plt.figure(figsize=(7, 4))
for t_val, c in zip([0.0, 0.25, 0.5, 1.0], ["C0", "C1", "C2", "C3"]):
    t = torch.full_like(x, t_val)
    with torch.no_grad():
        pred = model(torch.cat([x, t], 1)).cpu()
    plt.plot(x.cpu(), exact(x, t).cpu(), "k--", linewidth=1)
    plt.plot(x.cpu(), pred, c, label=f"PINN t={t_val}")
plt.plot([], [], "k--", label="exact")
plt.xlabel("x")
plt.ylabel("T")
plt.legend()
plt.title("1D heat equation: PINN vs exact")
plt.savefig("docs/week1_pinn_vs_exact.png", dpi=150)
plt.show()
