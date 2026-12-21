# PINN results over three seeds

Model: 4 x 50 tanh network trained by `physics/train_pinn.py` with the loss in `physics/loss.py`: 5000 Adam iterations,
learning rate 1e-3, loss weights 1 (PDE) / 10 (initial) / 10 (boundary), on the same 4000 / 500 / 1000 collocation points.
Because the collocation points are fixed, the seed changes only the network's initial weights.
Errors are measured against the exact solution on 20,000 fresh random points.

## Per seed

| Seed | Relative L2 error | Mean abs error | Mean abs residual | Max abs residual | Training time (s) |
|---|---|---|---|---|---|
| 0 | 4.61% | 4.74e-03 | 2.90e-02 | 4.20e-01 | 59 |
| 1 | 4.64% | 4.72e-03 | 2.81e-02 | 4.56e-01 | 65 |
| 2 | 3.05% | 3.10e-03 | 2.08e-02 | 3.95e-01 | 60 |
| **Mean** | 4.10% | 4.19e-03 | 2.60e-02 | 4.23e-01 | 61 |
| Std (sample) | 0.91% | 9.43e-04 | 4.46e-03 | 3.06e-02 | 3 |
| Min | 3.05% | 3.10e-03 | 2.08e-02 | 3.95e-01 | 59 |
| Max | 4.64% | 4.74e-03 | 2.90e-02 | 4.56e-01 | 65 |

Seeds used: 0, 1, 2 (3 runs).

## What it shows

- The relative L2 error is 4.10% on average, with a range of 3.05% to 4.64% across seeds (std 0.91%).
- The mean residual averages 2.60e-02 (range 2.08e-02 to 2.90e-02).
- DeepXDE's single run (4.11%) is inside this range, so the difference in accuracy is not clearly real.
- The average mean residual here is 3.3 times DeepXDE's (7.92e-03).
- Differences between variants that are smaller than the seed-to-seed range above should not be read as real.

## Loss weights (one run)

Seed 0 with the initial and boundary weights set to 1: relative L2 error 5.26%, mean residual 9.33e-03, max residual 1.78e-01.
The mean residual is lower than in every seed with weights 1 / 10 / 10, so the change is larger than the seed spread.

## Limitations

Three seeds is a small sample, so the standard deviation is a rough guide. The collocation points were not changed between seeds.
