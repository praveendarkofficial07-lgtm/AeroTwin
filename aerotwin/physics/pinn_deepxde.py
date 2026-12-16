"""Solve the 3D heat equation with DeepXDE and compare with the exact solution.

Same problem as train_heat.py: T_t = alpha (T_xx + T_yy + T_zz) on the unit cube,
T = 0 on the faces, T(x, y, z, 0) = sin(pi x) sin(pi y) sin(pi z).

Run:  python -m physics.pinn_deepxde
"""
import os
import time

os.environ.setdefault("DDE_BACKEND", "pytorch")  # must be set before importing deepxde

import numpy as np
import deepxde as dde

ALPHA = 0.1


def exact(x):
    """Exact solution. x has columns [x, y, z, t]."""
    return (
        np.sin(np.pi * x[:, 0:1])
        * np.sin(np.pi * x[:, 1:2])
        * np.sin(np.pi * x[:, 2:3])
        * np.exp(-3 * ALPHA * np.pi**2 * x[:, 3:4])
    )


def pde(x, y):
    dy_t = dde.grad.jacobian(y, x, i=0, j=3)
    dy_xx = dde.grad.hessian(y, x, i=0, j=0)
    dy_yy = dde.grad.hessian(y, x, i=1, j=1)
    dy_zz = dde.grad.hessian(y, x, i=2, j=2)
    return dy_t - ALPHA * (dy_xx + dy_yy + dy_zz)


def run(iterations=5000, num_domain=4000, num_boundary=1000, num_initial=500,
        n_eval=20000, seed=0, width=50, depth=4, lr=1e-3):
    """Train with DeepXDE and return error and residual numbers."""
    dde.config.set_random_seed(seed)
    icbc = getattr(dde, "icbc", dde)  # older DeepXDE versions keep these in dde

    geom = dde.geometry.Cuboid([0, 0, 0], [1, 1, 1])
    geomtime = dde.geometry.GeometryXTime(geom, dde.geometry.TimeDomain(0, 1))
    bc = icbc.DirichletBC(geomtime, lambda x: 0, lambda _, on_boundary: on_boundary)
    ic = icbc.IC(geomtime, exact_at_t0, lambda _, on_initial: on_initial)

    data = dde.data.TimePDE(
        geomtime, pde, [bc, ic],
        num_domain=num_domain, num_boundary=num_boundary,
        num_initial=num_initial, num_test=1000,
    )
    net = dde.nn.FNN([4] + [width] * depth + [1], "tanh", "Glorot normal")
    model = dde.Model(data, net)
    model.compile("adam", lr=lr)

    start = time.time()
    losshistory, _ = model.train(iterations=iterations)
    seconds = time.time() - start

    pts = np.random.default_rng(123).random((n_eval, 4))
    pred = model.predict(pts)
    ref = exact(pts)
    residual = np.abs(model.predict(pts, operator=pde))
    return {
        "rel_l2": float(np.linalg.norm(pred - ref) / np.linalg.norm(ref)),
        "mean_abs_error": float(np.abs(pred - ref).mean()),
        "mean_residual": float(residual.mean()),
        "max_residual": float(residual.max()),
        "final_loss": float(np.sum(losshistory.loss_train[-1])),
        "seconds": seconds,
        "iterations": iterations,
    }


def exact_at_t0(x):
    return np.sin(np.pi * x[:, 0:1]) * np.sin(np.pi * x[:, 1:2]) * np.sin(np.pi * x[:, 2:3])


if __name__ == "__main__":
    r = run()
    lines = [
        f"DeepXDE, {r['iterations']} Adam iterations, {r['seconds']:.0f} s",
        f"relative L2 error : {r['rel_l2']:.2%}",
        f"mean abs error    : {r['mean_abs_error']:.2e}",
        f"mean |residual|   : {r['mean_residual']:.2e}",
        f"max |residual|    : {r['max_residual']:.2e}",
        f"final train loss  : {r['final_loss']:.2e}",
    ]
    text = "\n".join(lines)
    print(text)
    with open("docs/pinn_deepxde_results.txt", "w") as f:
        f.write(text + "\n")
