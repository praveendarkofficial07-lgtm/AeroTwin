# DeepXDE PINN

## Setup
Same 3D heat problem as train_heat.py (alpha = 0.1, unit cube, zero faces,
initial condition sin(pi x) sin(pi y) sin(pi z)). DeepXDE with the PyTorch
backend, a 4 x 50 tanh network, 4000 domain, 1000 boundary and 500 initial
points, 5000 Adam iterations, seed 0. Evaluated on 20,000 random points.

## Results
| | DeepXDE | My PyTorch PINN |
|---|---|---|
| Relative L2 error | 4.11% | about 4% (docs/eval_metrics.txt) |
| Mean abs error | 4.31e-03 | 4.41e-03 (docs/experiments.md) |
| Mean residual | 7.92e-03 | 2.91e-02 (docs/audit_report.txt) |
| Max residual | 8.58e-02 | 6.08e-01 (docs/audit_report.txt) |
| Training time | 95 s | 69 s |

## What I noticed
DeepXDE is slightly closer to the exact solution: its mean absolute error is 4.31e-03 versus 4.41e-03 for my PyTorch PINN, and its PDE residuals are much lower (mean 7.92e-03 vs 2.91e-02, max 8.58e-02 vs 6.08e-01). However, my PyTorch PINN trained faster (69 s vs 95 s) and gave me more direct control over the training loop, whereas DeepXDE required less boilerplate code to set up the problem.

## Loss weights experiment
Same run (4 x 50 network, 5000 Adam iterations, seed 0) with the initial and boundary
terms weighted 1 instead of 10:

| | weights 1/10/10 | weights 1/1/1 | DeepXDE |
|---|---|---|---|
| Relative L2 error | 4.61% | 5.26% | 4.11% |
| Mean abs error | 4.74e-03 | 5.46e-03 | 4.31e-03 |
| Mean residual | 2.90e-02 | 9.33e-03 | 7.92e-03 |
| Max residual | 4.20e-01 | 1.78e-01 | 8.58e-02 |

Equal weights cut the mean residual by about 3x, close to DeepXDE's, but the error against
the exact solution went up a little. DeepXDE's default is equal weights (see the check
of physics/pinn_deepxde.py). I only have one run of each, so I cannot yet say whether the
accuracy difference is real; the three-seed runs will show.
