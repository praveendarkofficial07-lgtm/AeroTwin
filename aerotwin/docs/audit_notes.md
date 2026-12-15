# Physics audit notes

Script: `physics_audit.py` (report in `audit_report.txt`, plots in `audit_residual.png`).
Model: 3D heat PINN, 64 neurons x 4 layers, 5000 epochs. Temperature values are
supervised only at t = 0 and on the cube faces, so everywhere else the model is
constrained by the PDE alone. The audit uses 50,000 fresh random points for the
residual and 100,000 for the heat balance.

## Results
- PDE residual |T_t - alpha * laplacian(T)|: mean 2.9e-02, median 2.0e-02,
  99th percentile 0.17, maximum 0.61.
- By time: mean residual falls from 6.1e-02 (t < 0.2) to 1.5e-02 (t > 0.8).
- Worst points: all ten have t < 0.05 and lie within 0.05 of a face; six of the ten
  are within 0.05 of two faces (an edge or corner).
- By distance to the nearest face: mean 3.3e-02 within 0.1 of a face, 2.5e-02 to
  2.8e-02 further inside, so the error is not only a boundary effect.
- Heat balance (mean temperature over the cube): the PINN is 0.4% above the exact
  value at t = 0, 5.99% at t = 0.4, 17.2% at t = 0.9 and 13.8% at t = 1.0. The PINN
  decays too slowly.

## Interpretation
- The model satisfies the heat equation approximately, not strictly.
- The largest residuals sit near t = 0 and near the edges and corners, where the
  initial and boundary conditions meet.
- The overall relative L2 error of 4.5% understates the late-time error, because
  the temperature is small at late times and contributes little to that metric.
- By a rough estimate the residual is about 10% of the size of the physics terms
  early on and about 25% to 30% late.

## Next steps
1. L-BFGS fine-tuning after Adam to lower the residual floor.
2. More collocation points near t = 0 and near the faces (residual-based refinement).
3. A higher weight on the PDE term (currently 1, against 10 for the initial and
   boundary terms).
4. A larger network (the 128 x 4 network had 2.17% relative error).
Re-run the audit after each change and compare the heat balance drift.
