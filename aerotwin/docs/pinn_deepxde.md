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