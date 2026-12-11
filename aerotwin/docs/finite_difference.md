# Finite difference method notes

## What it is
(Explain in 2–3 sentences: derivatives are replaced by differences between neighbouring grid points.)

## The heat equation
T_t = alpha * (T_xx + T_yy + T_zz)

## Discretisation
- Time:  T_t  ≈ (T_new - T_old) / dt
- Space: T_xx ≈ (T[i+1] - 2*T[i] + T[i-1]) / dx^2   (same for y and z)

## Update rule (explicit scheme)
T_new = T_old + alpha * dt * (laplacian of T_old)

## Stability
Explicit scheme in 3D needs dt <= dx^2 / (6 * alpha), otherwise it blows up.
(Write why this matters.)

## How I will use it in AeroTwin
- Day 2: build the 3D solver in data/fd_solver.py
- Day 3: test it against the exact solution
- Day 4: generate synthetic sensor data from it