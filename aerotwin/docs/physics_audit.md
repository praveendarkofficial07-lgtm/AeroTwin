# Physics audit

Model: `outputs/pinn.pt` (4 x 50 tanh network, 5000 Adam iterations, trained by `physics/train_pinn.py`).
Script: `physics/audit.py`. Every check uses fresh random points that were not used in training.
The problem has an exact solution, `sin(pi x) sin(pi y) sin(pi z) exp(-3 alpha pi^2 t)` with alpha = 0.1,
which is what makes these checks possible.

## Summary

- **Heat equation:** satisfied approximately, not exactly. Mean |residual| is 2.89e-02 on fresh points (median 1.92e-02, 99th percentile 1.81e-01, worst point found 5.13e-01).
- **Boundary:** mean |T| on the faces is 8.50e-03 (largest 6.04e-02); it should be 0.
- **Initial condition:** relative error 2.59% (largest absolute error 5.90e-02).
- **Maximum principle:** violated. The network predicts values as low as -0.0516, and 9.2% of fresh points are negative; temperatures cannot be negative here.
- **Interior box with no collocation points:** the model trained without the box has mean absolute error 1.16e-02 inside the box and 6.75e-03 outside (worse inside; ratio 1.72).

## 1. PDE residual

| Points | Count | Mean | Median | 99th percentile | Max |
|---|---|---|---|---|---|
| Fresh random points | 50000 | 2.89e-02 | 1.92e-02 | 1.81e-01 | 5.13e-01 |
| Training collocation points | 4000 | 2.87e-02 | 1.93e-02 | 1.80e-01 | 3.65e-01 |

If the residual is clearly lower at the collocation points than at fresh points, the network has partly
memorised those points instead of learning the equation.

## 2. Boundary and initial conditions

| Check | Points | Mean abs error | Max abs error | Relative error |
|---|---|---|---|---|
| Faces: T should be 0 | 20000 | 8.50e-03 | 6.04e-02 | n/a |
| t = 0: T should be sin(pi x) sin(pi y) sin(pi z) | 20000 | 7.10e-03 | 5.90e-02 | 2.59% |

## 3. Maximum principle

With T = 0 on the faces and initial values between 0 and 1, the temperature must stay between 0 and 1,
and the largest temperature in the cube must not increase with time.

- Lowest predicted value over 100000 fresh points: -0.0516 at (x, y, z, t) = (0.398, 0.988, 0.988, 0.036).
- Highest predicted value: 0.9973. Fraction below 0: 9.18%. Fraction above 1: 0.00%.
- The largest temperature over 20,000 fixed spatial points increased between 0 of 10 successive time steps (by more than 1e-3).

| t | 0.0 | 0.1 | 0.2 | 0.3 | 0.4 | 0.5 | 0.6 | 0.7 | 0.8 | 0.9 | 1.0 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Largest T, PINN | 1.0103 | 0.7413 | 0.5509 | 0.4126 | 0.3087 | 0.2300 | 0.1709 | 0.1269 | 0.0947 | 0.0715 | 0.0548 |
| Largest T, exact | 0.9997 | 0.7435 | 0.5529 | 0.4112 | 0.3058 | 0.2275 | 0.1692 | 0.1258 | 0.0936 | 0.0696 | 0.0518 |

## 4. Interior box with no collocation points (0.3 < x, y, z < 0.7, all t)

A second network was trained with the same settings but with every interior and initial point inside the box removed (257 interior and 37 initial points). Inside the box it was held to the heat equation
only through the points around it. Errors are measured against the exact solution on fresh points.

| Model | Region | Relative L2 error | Mean abs error | Mean residual |
|---|---|---|---|---|
| Regular model (all points) | inside the box | 1.04% | 2.77e-03 | 2.32e-02 |
| Regular model (all points) | outside the box | 5.48% | 4.89e-03 | 2.94e-02 |
| Trained without the box | inside the box | 3.65% | 1.16e-02 | 4.51e-02 |
| Trained without the box | outside the box | 7.20% | 6.75e-03 | 3.36e-02 |

## What this audit proves

- At the points sampled, the trained network satisfies the heat equation up to the residual sizes in section 1, the boundary and
  initial conditions up to the errors in section 2, and the maximum principle as reported in section 3.
- Because the checks use fresh points, the numbers describe how the network behaves away from the points it was trained on.
- Section 4 shows how accurate the network is in a region where the heat equation was the only guide, because no training
  point lay inside it.

## What it does not prove

- A finite sample cannot prove the equation holds at every point. The maximum values are the worst points found, not the true worst case.
- It does not show the network is correct for another geometry, material or boundary condition. This problem has an exact solution;
  the blade does not, so the same checks cannot measure error there (Week 3).
- Residual size alone does not guarantee a small error: a network can have a small residual and still miss the right solution.
