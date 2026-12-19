"""Physics-informed loss for the heat equation T_t = alpha * laplacian(T) on the unit cube.

Three terms, each a mean squared error, combined with adjustable weights:
  pde      residual of the heat equation at interior collocation points (autograd)
  ic       initial condition T(x, y, z, 0) = sin(pi x) sin(pi y) sin(pi z)
  bc       boundary condition T = 0 on every face of the cube
"""

import torch

from physics.heat import exact_solution, heat_residual


def pde_loss(model, pts, alpha):
    """Mean squared heat-equation residual at interior points (columns x, y, z, t)."""
    return heat_residual(model, pts, alpha).pow(2).mean()


def initial_loss(model, pts):
    """Mean squared error against the initial temperature at points with t = 0."""
    target = exact_solution(pts, 0.0)  # at t = 0 the exact solution is the initial condition
    return (model(pts) - target).pow(2).mean()


def boundary_loss(model, pts):
    """Mean squared temperature on the cube faces (the faces are held at T = 0)."""
    return model(pts).pow(2).mean()


def total_loss(model, pts_f, pts_i, pts_b, alpha, w_pde=1.0, w_ic=10.0, w_bc=10.0):
    """Weighted sum of the three terms. Returns (total, {"pde": ..., "ic": ..., "bc": ...})."""
    terms = {
        "pde": pde_loss(model, pts_f, alpha),
        "ic": initial_loss(model, pts_i),
        "bc": boundary_loss(model, pts_b),
    }
    total = w_pde * terms["pde"] + w_ic * terms["ic"] + w_bc * terms["bc"]
    return total, terms
