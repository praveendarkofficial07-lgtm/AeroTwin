# PINN against the finite difference solution

## Setup
- Model: `outputs/pinn.pt`, trained by `physics/train_pinn.py` with the loss in `physics/loss.py`:
  4 x 50 tanh network, 5000 Adam iterations, seed 0, loss weights 1 (PDE) / 10 (initial) / 10 (boundary),
  on the 4000 / 500 / 1000 Sobol collocation points.
- Reference: the explicit finite difference solver in `data/fd_solver.py` on a 33 x 33 x 33 grid. At t = 0.1, 0.5
  and 1.0 it differs from the exact solution by at most 3.0e-04, 4.6e-04 and 2.1e-04, so it is a fair reference.
- Script: `python -m physics.compare`. It evaluates the network at every grid point, subtracts the finite
  difference field, and plots the error and the PDE residual on the three mid-planes (x = 0.5, y = 0.5, z = 0.5)
  at the three times.

## Results
| t | Mean error | Max error | Where the max error is (x, y, z) | Relative L2 error | Mean residual | Max residual | Where the max residual is |
|---|---|---|---|---|---|---|---|
| 0.1 | 6.10e-03 | 6.22e-02 | (0.41, 1.00, 1.00) | 3.55% | 6.12e-02 | 3.88e-01 | (0.47, 1.00, 0.00) |
| 0.5 | 5.64e-03 | 4.54e-02 | (0.28, 1.00, 1.00) | 9.47% | 2.24e-02 | 1.08e-01 | (0.00, 1.00, 0.34) |
| 1.0 | 3.16e-03 | 2.94e-02 | (0.19, 1.00, 1.00) | 25.67% | 1.85e-02 | 8.82e-02 | (0.00, 0.06, 0.00) |

Errors and residuals are measured on the whole grid, including the faces.

![Absolute error |PINN - FD|](fig_errors.png)

![Absolute PDE residual of the PINN](fig_residuals.png)

## What the numbers say
1. **The largest error is on the same cube edge at all three times**: y = 1 and z = 1, where two faces meet and the
   temperature should be exactly 0.
2. **The largest residual is also on a cube edge at every time**, though not always the same edge:
   (y = 1, z = 0), then (x = 0, y = 1), then (x = 0, z = 0).
3. **The error is concentrated, not spread evenly**: the maximum error is about 10 times the mean at every time.
4. **The absolute error falls with time but the relative error grows**, from 3.55% to 9.47% to 25.67%, because
   the temperature decays faster than the error does. The late-time field is the weakest part of the model.
   The earlier audit of the first model showed the same weakness as a drift in the total heat in the cube.
5. **The residual is largest early**: the mean residual at t = 0.1 is more than three times the value at t = 1.0.

## Possible causes (not tested)
- At an edge two boundary conditions apply at once, which may be hard for a smooth network to satisfy.
- The loss is an absolute error, so the small late-time field contributes little to it. A relative or
  time-weighted loss may help the late times.

## Review of `physics/loss.py`
Comments for the pull request:
1. `initial_loss` gets its target by calling `exact_solution(pts, 0.0)`. That ties the loss to this one test
   problem and passes `alpha = 0.0` as a trick. Suggest an explicit `initial_condition(pts)` function, which the
   hot-wall case (initial temperature 0) also needs.
2. `boundary_loss` assumes T = 0 on every face, so the hot-wall reference (T = 1 at x = 0) cannot be trained
   with it. Suggest passing the target boundary values.
3. `total_loss` defaults to weights 1 / 10 / 10, chosen by hand. The equal-weights experiment in
   `docs/pinn_deepxde.md` cut the mean residual by about 3x, so the choice matters and should be documented.
4. `pde_loss` is an unnormalised mean squared residual, so late times with small temperatures count for little.
   The relative error above grows with time, which suggests trying a relative or time-weighted version.
5. The tests cover the exact solution, a random network, a wrong answer, the weights and differentiability.
   Missing: a test of `boundary_loss` and `initial_loss` alone against hand-computed values.

What is good: clear docstrings, each term returned separately for logging, and tests that check the behaviour
the task asked for.

## Limitations
One model and one seed. The figures show three mid-planes and three times only. The finite difference field has
its own error of about 3e-04 to 5e-04.
