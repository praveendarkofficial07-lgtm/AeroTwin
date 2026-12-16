"""Collocation point generator for the 3D heat PINN.

Points are rows of [x, y, z, t], all inside the unit cube with t in [0, 1].
  interior  random points inside the cube (the PDE is enforced here)
  boundary  points on one of the six faces (T = 0 is enforced here)
  initial   points at t = 0 (T = sin(pi x) sin(pi y) sin(pi z) is enforced here)

Run:  python -m physics.collocation
"""
import math
import os

import numpy as np
from scipy.stats import qmc

DIM = 3  # spatial dimensions


def _unit_points(n, d, method, seed):
    """n points in [0, 1]^d, either 'random' or 'sobol'."""
    if method == "random":
        return np.random.default_rng(seed).random((n, d))
    if method == "sobol":
        sampler = qmc.Sobol(d=d, scramble=True, seed=seed)
        m = max(1, math.ceil(math.log2(n)))  # Sobol is balanced for 2**m points
        return sampler.random_base2(m)[:n]
    raise ValueError(f"method must be 'random' or 'sobol', got {method!r}")


def interior_points(n, method="random", seed=0):
    """n points inside the cube, t in [0, 1]. Shape (n, DIM + 1)."""
    return _unit_points(n, DIM + 1, method, seed)


def initial_points(n, method="random", seed=0):
    """n points at t = 0. Shape (n, DIM + 1)."""
    pts = _unit_points(n, DIM + 1, method, seed)
    pts[:, -1] = 0.0
    return pts


def boundary_points(n, method="random", seed=0):
    """n points on the six faces, shared out evenly. Shape (n, DIM + 1)."""
    pts = _unit_points(n, DIM + 1, method, seed)
    rows = np.arange(n)
    axis = rows % DIM            # which coordinate is fixed: x, y or z
    side = (rows // DIM) % 2     # fixed to 0 or to 1
    pts[rows, axis] = side
    return pts


def generate(n_interior=4000, n_boundary=1000, n_initial=500, method="random", seed=0):
    """All three sets as a dict of arrays."""
    return {
        "interior": interior_points(n_interior, method, seed),
        "boundary": boundary_points(n_boundary, method, seed + 1),
        "initial": initial_points(n_initial, method, seed + 2),
    }


def save(path="outputs/collocation.npz", **kwargs):
    """Generate points and save them to an .npz file. Returns the dict."""
    sets = generate(**kwargs)
    folder = os.path.dirname(path)
    if folder:
        os.makedirs(folder, exist_ok=True)
    np.savez(path, method=kwargs.get("method", "random"), **sets)
    return sets


if __name__ == "__main__":
    for method in ("random", "sobol"):
        sets = save(f"outputs/collocation_{method}.npz", method=method)
        print(method, {k: v.shape for k, v in sets.items()})
    # the file named in the worksheet
    save("outputs/collocation.npz", method="sobol")
    print("saved outputs/collocation.npz (sobol)")
