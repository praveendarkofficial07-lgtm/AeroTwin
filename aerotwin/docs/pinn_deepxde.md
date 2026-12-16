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
[2 to 3 sentences in your own words: which is closer to the exact solution,
and which was shorter to write.]