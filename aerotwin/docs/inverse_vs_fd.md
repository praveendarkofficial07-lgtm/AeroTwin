# Inverse Solver Comparison: PINN vs. Classical FD Baseline

Both methods were evaluated on the same synthetic sensor datasets (`alpha_true = 0.05`, `init_alpha = 0.02`) across **20, 10, and 5 sensors** and **0%, 2%, and 5% Gaussian noise**.

| Sensors | Noise | PINN α | PINN Err | PINN Time | FD α | FD Err | FD Time |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| 20 | 0% | 0.05093 | 1.86% | 18.9s | 0.05000 | 0.00% | 0.0067s |
| 20 | 2% | 0.05102 | 2.04% | 17.7s | 0.05007 | 0.14% | 0.0009s |
| 20 | 5% | 0.05115 | 2.30% | 17.7s | 0.05016 | 0.33% | 0.0009s |
| 10 | 0% | 0.05085 | 1.70% | 18.0s | 0.05000 | 0.00% | 0.0009s |
| 10 | 2% | 0.05100 | 2.01% | 17.7s | 0.05014 | 0.28% | 0.0009s |
| 10 | 5% | 0.05107 | 2.14% | 17.7s | 0.05035 | 0.70% | 0.0011s |
| 5 | 0% | 0.04944 | 1.13% | 17.8s | 0.05000 | 0.00% | 0.0009s |
| 5 | 2% | 0.04975 | 0.50% | 17.7s | 0.05018 | 0.36% | 0.0009s |
| 5 | 5% | 0.05019 | 0.39% | 17.7s | 0.05038 | 0.76% | 0.0007s |

## Key Takeaways
- **Speed:** Classical nonlinear least-squares (`scipy.optimize.least_squares`) runs in **<0.01s** (~2,000× faster than the 2,000-step Adam PINN) when the exact analytical forward model is known.
- **Accuracy:** Both methods recover `alpha = 0.05` reliably across all tested noise and sensor counts (PINN: `0.39%–2.30%`, FD: `0.00%–0.76%`).
- **Why keep the PINN:** Unlike the analytical FD baseline, the PINN generalizes to arbitrary 3D blade geometries and unknown boundary conditions without rewriting the solver mesh.
