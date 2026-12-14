# Work distribution

AeroTwin was built by one person, Praveen K. The Week 1 worksheet splits the work
across three members; this table shows how each member's tasks were covered and
which commit contains the work. All work is on `main` with no feature branches, so
there were no merge conflicts to resolve.

| Day | Member 1 tasks | Member 2 tasks | Member 3 tasks |
|---|---|---|---|
| 1 | Repository and starter code (initial commits) | Finite difference notes (`2a127fa`) | React app skeleton (initial commits) |
| 2 | Boundary and initial point sampling (`d566704`) | 3D finite difference heat solver (`b653a3f`) | Procedural blade geometry (`aacb8bb`, fix `afeaa50`) |
| 3 | Compare three network sizes (`c06ee64`) | Test finite difference solver (`9c06cc6`) | 3D scene with lights and rotation (`40e3b5b`) |
| 4 | Evaluation script and loss curve (`664ead9`) | Synthetic sensor data generator (`564f5b5`) | Wireframe and reset controls (`a914c17`) |
| 5 | Review and work distribution (this file) | EDA notebook | Frontend README and screenshot |

## Folder map

| Worksheet path | Path in this repo |
|---|---|
| ml/physics/heat.py | physics/heat.py |
| ml/data/fd_solver.py | data/fd_solver.py |
| frontend/ | dashboard/ |

## Review notes

- Tests: five automated tests for the solver pass (`python -m pytest`).
- Reproducibility: training scripts use a fixed random seed.
- Known issue: the maximum PDE residual of the trained PINN (0.58) is larger than
  the mean (0.029). This is to be investigated before the physics audit.
- A setup mistake on Day 2 left a stray shell line in two dashboard files; it was
  fixed in a separate commit (`afeaa50`).
