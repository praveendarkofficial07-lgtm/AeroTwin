# AeroTwin: Daily Log (Week 1)

Solo project by Praveen K. The worksheet splits Week 1 across three roles
(Model, Data, Dashboard); one person completed all three. See
`week1_tasks.md` for the mapping from worksheet paths to this repo's folders.

## Day 1 (Worksheet date 10 Dec): Setup, notes, app skeleton

**Goal:** repository, method notes, and a running React app.

| Task | Result | Evidence |
|---|---|---|
| Repository and starter code | Done | Initial commit, project source files commit |
| Task split document | Done | `docs/week1_tasks.md` |
| Finite difference notes | Done | `docs/finite_difference.md` |
| React app skeleton | Done | `dashboard/` (Vite + React + Three.js) |

**What was built**
- Python environment (PyTorch, NumPy, Matplotlib, DeepXDE) and the repo structure:
  `physics/`, `models/`, `data/`, `notebooks/`, `dashboard/`, `docs/`.
- A PINN for the heat equation `T_t = alpha * laplacian(T)`:
  - `physics/heat.py`: PDE residual computed with autograd, plus the exact
    solution used for validation.
  - `models/pinn.py`: fully connected network, 4 hidden layers x 64 neurons, tanh.
  - `train_heat.py`: three-part loss (PDE + initial condition + boundary).
- Validation results:
  - 1D rod: mean absolute error about 3e-3 against the analytic solution.
  - 3D cube (x, y, z, t): final mean absolute error 5.4e-3, PDE residual 2.2e-3,
    trained on the Apple GPU (MPS).
- React dashboard showing the AeroTwin title and a 3D turbine blade mesh
  (NACA 0012 section, tapered and twisted) coloured by a temperature map.
  The colours are a placeholder, not PINN output yet.

**Deviations from the worksheet**
- Folder names follow the project brief (`physics/`, `dashboard/`) instead of
  the worksheet's `ml/` and `frontend/`.
- No member branches, because this is a solo project; all work is on `main`.

## Day 2 (Worksheet date 11 Dec): Sampling, solver, blade geometry

**Goal:** reusable point sampling, a classical reference solver, and a modular blade.

| Task | Result | Evidence |
|---|---|---|
| Boundary and initial point sampling | Done | `physics/heat.py` |
| 3D finite difference heat solver | Done | `data/fd_solver.py` |
| Procedural blade geometry | Done | `dashboard/src/bladeGeometry.js` |

**1. Point sampling (`physics/heat.py`)**
Added `sample_interior`, `sample_initial` and `sample_boundary`, moved out of
`train_heat.py`. Check: the 3D training run after the refactor reproduced the
earlier output exactly (same seed, same numbers), so behaviour did not change.

**2. Finite difference solver (`data/fd_solver.py`)**
Explicit scheme on a 33 x 33 x 33 grid of the unit cube with zero temperature on
the faces. The time step follows the stability limit `dt <= dx^2 / (6 * alpha)`.
Check against the exact solution at t = 1, alpha = 0.1:

| Quantity | Value |
|---|---|
| Peak temperature, solver | 0.05156 |
| Peak temperature, exact | 0.05177 |
| Max absolute error | 2.09e-04 |

This solver is the classical baseline for comparing the PINN and for generating
synthetic sensor data. A formal unit test is planned for Day 3.

**3. Blade geometry (`dashboard/src/bladeGeometry.js`)**
The mesh builder now lives apart from the React component and accepts a
temperature function. Later weeks can pass PINN predictions into it without
changing the rendering code.

**Issue and fix**
While splitting the blade files, a shell command line was accidentally saved as
the first line of `Blade.jsx` and `bladeGeometry.js`. The app showed a blank
white page. The stray lines were removed and the app was re-checked in the
browser; the fix is in its own commit rather than a rewritten history.

## Known limitations (as of end of Day 2)
- The PINN is trained on a unit cube, not on the blade geometry.
- Blade colours are still a placeholder field.
- The PINN and the dashboard are not connected yet.
- The finite difference solver has no automated test yet.
- The "about 5% relative error" figure in the Week 1 report is an estimate; a
  measured relative L2 error is still to be added.

## Next (Day 3)
Compare three network sizes (`docs/experiments.md`), test the solver against the
exact solution (`tests/test_fd.py`), and finish the 3D viewer with lights and
rotation (`Blade3D.jsx`).

## Day 3: Network sizes, solver tests, viewer

- Compared three network sizes (same seed, 5000 epochs, 20,000 test points):
  relative L2 error 7.45% (32x3), 4.04% (64x4), 2.17% (128x4); time 33 s, 69 s, 132 s.
- Added five tests for the finite difference solver; all pass. Error drops about 4x
  for each doubling of grid resolution (3.3e-03, 8.4e-04, 2.1e-04).
- Moved the canvas, lights and orbit controls into `Blade3D.jsx`.

## Day 4: Sensors, evaluation, viewer controls

- `data/make_sensors.py`: 20 sensors x 11 times = 220 noisy readings (noise std 1e-3).
- `evaluate.py`: mean abs error 5.2e-03, relative L2 error 4.5%, mean PDE residual
  2.9e-02, max PDE residual 0.58 (to investigate). Saves curves and a slice plot.
- Added wireframe toggle and reset-view button to the viewer.
## Day 3: Network sizes, solver tests, viewer

- Compared three network sizes (same seed, 5000 epochs, 20,000 test points):
  relative L2 error 7.45% (32x3), 4.04% (64x4), 2.17% (128x4); time 33 s, 69 s, 132 s.
- Added five tests for the finite difference solver; all pass. Error drops about 4x
  for each doubling of grid resolution (3.3e-03, 8.4e-04, 2.1e-04).
- Moved the canvas, lights and orbit controls into `Blade3D.jsx`.

## Day 4: Sensors, evaluation, viewer controls

- `data/make_sensors.py`: 20 sensors x 11 times = 220 noisy readings (noise std 1e-3).
- `evaluate.py`: mean abs error 5.2e-03, relative L2 error 4.5%, mean PDE residual
  2.9e-02, max PDE residual 0.58 (to investigate). Saves curves and a slice plot.
- Added wireframe toggle and reset-view button to the viewer.
