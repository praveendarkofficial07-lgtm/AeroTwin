import csv
import torch
import matplotlib.pyplot as plt

from models.pinn import PINN
from physics.heat import (
    exact_solution,
    heat_residual,
    sample_boundary,
    sample_initial,
    sample_interior,
)

SPATIAL_DIM = 3  # try 1 first, then 3
ALPHA = 0.1
EPOCHS = 5000
N_F, N_IC, N_BC = 4000, 500, 1000

torch.manual_seed(42)
device = (
    "cuda"
    if torch.cuda.is_available()
    else "mps"
    if torch.backends.mps.is_available()
    else "cpu"
)


def main():
    dim = SPATIAL_DIM
    model = PINN(in_dim=dim + 1).to(device)
    opt = torch.optim.Adam(model.parameters(), lr=1e-3)
    sched = torch.optim.lr_scheduler.StepLR(opt, step_size=1500, gamma=0.5)
    history = []

    for epoch in range(EPOCHS + 1):
        pts_f = sample_interior(N_F, dim, device)
        pts_i = sample_initial(N_IC, dim, device)
        pts_b = sample_boundary(N_BC, dim, device)

        loss_pde = heat_residual(model, pts_f, ALPHA).pow(2).mean()
        loss_ic = (model(pts_i) - exact_solution(pts_i, ALPHA)).pow(2).mean()
        loss_bc = model(pts_b).pow(2).mean()
        loss = loss_pde + 10 * loss_ic + 10 * loss_bc

        opt.zero_grad()
        loss.backward()
        opt.step()
        sched.step()

        if epoch % 250 == 0:
            with torch.no_grad():
                test = torch.rand(2000, dim + 1, device=device)
                err = (model(test) - exact_solution(test, ALPHA)).abs().mean().item()
            history.append((epoch, loss.item(), loss_pde.item(), err))
            print(
                f"{epoch:5d} | loss {loss.item():.2e} | PDE {loss_pde.item():.2e} | err {err:.2e}"
            )

        torch.save(model.state_dict(), f"models/pinn_{dim}d.pt")

    with open(f"docs/training_history_{dim}d.csv", "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["epoch", "loss", "pde", "mean_abs_err"])
        writer.writerows(history)

    ep, tot, pde, err = zip(*history)
    plt.figure(figsize=(6, 4))
    plt.semilogy(ep, tot, label="total loss")
    plt.semilogy(ep, pde, label="PDE residual")
    plt.semilogy(ep, err, label="error vs exact")
    plt.xlabel("epoch")
    plt.legend()
    plt.title(f"{dim}D heat PINN training")
    plt.savefig(f"docs/week1_training_{dim}d.png", dpi=150)
    plt.close()


if __name__ == "__main__":
    main()
