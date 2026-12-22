# Week 2 viva answers: the physics, the reference solver and the data

## 1. State the equation and the exact solution.
The heat equation is T_t = alpha (T_xx + T_yy + T_zz) with alpha = 0.1, on the unit cube with T = 0 on the faces and initial temperature
sin(pi x) sin(pi y) sin(pi z). The solution keeps that shape and decays: T = sin(pi x) sin(pi y) sin(pi z) exp(-3 alpha pi^2 t). The
decay rate is 3 alpha pi^2, about 2.96. Having an exact solution is what lets me measure the error of the PINN.

## 2. How does the collocation point generator work, and why Sobol?
`physics/collocation.py` makes three sets of rows [x, y, z, t]: interior points anywhere in the cube, initial points with t = 0, and
boundary points where one coordinate is fixed to 0 or 1, rotating through x, y, z and both sides so the six faces share the points evenly.
Sobol sequences are low-discrepancy, so they leave fewer gaps and clumps than random points of the same number.

## 3. How does the finite difference solver work?
It is an explicit scheme on a 33 x 33 x 33 grid. At each step the new temperature is the old one plus alpha times dt times the Laplacian, where
the Laplacian uses the six neighbours: (sum of the six neighbours minus 6 times the centre) divided by dx squared. The faces are reset to 0
after every step.

## 4. What is the stability limit?
For the explicit scheme in 3D, dt must be at most dx squared divided by (6 alpha), or the values grow without bound. I use 0.9 times that.

## 5. How do you know the solver is correct?
Five tests in `tests/test_fd.py`. At 33 points per axis the largest difference from the exact solution is 2.09e-04. The error shrinks about four times
each time the grid is refined (3.3e-03, 8.4e-04, 2.1e-04 for 9, 17, 33 points), which is second-order accuracy as expected. The faces stay at 0 and the peak
temperature decays. At t = 0.1, 0.5 and 1.0 it is within 3.0e-04, 4.6e-04 and 2.1e-04 of the exact solution, so it is a fair reference.

## 6. What is the maximum principle and how does the hot wall reference use it?
Without heat sources, the temperature cannot go above the largest boundary or initial value or below the smallest. In `data/generate_hotwall.py` the face
x = 0 is held at T = 1, the other faces at 0, and the inside starts at 0, so T must stay between 0 and 1 at all times. The tests check this, check that
the boundary values never change, that the inside keeps warming (mean interior temperature 0.1445 at t = 0.5 and 0.1617 at t = 1), and that on the centre
line it gets cooler away from the hot wall.

## 7. Describe the sensor data.
It is synthetic. `data/make_sensors.py` reads the solver's solution at 20 fixed interior positions (between 0.1 and 0.9 on every axis) at 11 times,
giving 220 readings, and adds Gaussian noise with standard deviation 1e-3. The true temperature runs from 0.0087 to 0.4987. The signal-to-noise ratio
is about 335 at the first time and 23 at the last, so late readings are the noisiest in relative terms. `data/sensors.py` loads it and checks it, and
`docs/week2_data_notes.md` describes it.

## 8. What is the catch in that data?
The "true" values come from the solver with interpolation between grid points, so they differ from the analytic solution by up to 1.7e-03, which is larger than the
noise. Even the exact solution would miss some readings by about that much. Week 3 has to allow for this.

## 9. How will the inverse problem use it?
alpha is treated as unknown. It becomes a trainable parameter in the PDE residual, and the loss adds the misfit to the noisy sensor readings. The aim is to recover
alpha = 0.1 from the data alone. As a check, a straight-line fit of ln(T) against time at each sensor gave a median alpha of 0.1002 (range 0.0971 to 0.1042), so the
readings carry enough information.

## 10. What does the comparison with the finite difference solver show?
The PINN error is concentrated on the cube edges, and its relative error grows from 3.55% at t = 0.1 to 25.67% at t = 1.0. The details are in
`docs/pinn_vs_fd.md` and the figures `fig_errors.png` and `fig_residuals.png`.

## 11. What did you find in the review of `loss.py`?
The initial-condition target is taken from the exact solution with alpha set to 0, which ties the loss to this one problem. The boundary loss assumes T = 0, so it cannot
train the hot-wall case. The weights 1 / 10 / 10 are hand-chosen and matter. The residual is not normalised, so late times count for little. The tests do not check the
boundary and initial terms alone.

## 12. What are the limits?
A 33-point grid is coarse, and an explicit scheme gets slow on finer grids. The cube is not the blade; a real blade needs a CAD mesh and a finite element or CFD
reference. The sensor data is synthetic.
