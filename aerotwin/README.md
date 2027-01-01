# AeroTwin — 3D Turbine Blade Digital Twin

**Author & Owner:** Praveen K (`Praveen` branch)

AeroTwin predicts 3D heat diffusion across a turbine blade using a **Physics-Informed Neural Network (PINN)**, validates it against a classical finite-difference (FD) solver, recovers unknown thermal diffusivity (`alpha`) from sparse noisy sensor data, and visualises everything in an interactive real-time React/Three.js dashboard.

## Complete Task Schedule & Status (Owned by Praveen K)

| Date | Deliverable | Key Files | Status |
| :--- | :--- | :--- | :---: |
| **Sat 26 Dec** | Inverse solver (trainable `log_alpha`), hidden-alpha datasets (`0.03, 0.05, 0.08` x `0%, 2%, 5%`), 20 blade sensor markers | `ml/inverse.py`, `data/make_inverse_data.py`, `SensorMarkers.jsx` | Done |
| **Sun 27 Dec** | Sensor-data inverse runs, classical FD least-squares baseline, Play/Pause + speed controls | `ml/inverse_fd.py`, `docs/inverse_results.md`, `App.jsx` | Done |
| **Mon 28 Dec** | Noise & sensor-count study (`20, 10, 5` x `0%, 2%, 5%`), FD baseline table, `AlphaPanel` | `ml/inverse_study.py`, `docs/inverse_fd_baseline.md`, `AlphaPanel.jsx` | Done |
| **Tue 29 Dec** | Auto-export `inverse_result.json`, PINN vs FD report, interactive `SensorInspector` | `ml/inverse.py`, `docs/inverse_vs_fd.md`, `SensorInspector.jsx` | Done |
| **Wed 30 Dec** | Real-time heat monitoring chart (`LiveChart`), HUD status pills, end-to-end tests & Week 3 summary | `LiveChart.jsx`, `tests/test_inverse_json.py`, `docs/week3_summary.md` | Done |
| **Thu 31 Dec** | FD grid timing benchmark, blade page test notes, unified README & repo wrap-up | `data/fd_timing.json`, `docs/frontend_test_notes.md`, `README.md` | Done |
| **Fri 1 Jan** | Hybrid forward training (`--sensors`), mesh ingestion (STL/OBJ), sensor marker click linking | `ml/train_pinn.py`, `ml/mesh_io.py`, `SensorMarkers.jsx` | Planned |
| **Sat 2 Jan** | Energy conservation audit, CPU/GPU benchmark, diverging PINN-minus-FD color scale | `ml/audit.py`, `ml/benchmark.py`, `Blade3D.jsx`, `Legend.jsx` | Planned |
| **Sun 3 Jan** | Project evaluation report, dataset card, benchmark performance page | `docs/report.md`, `docs/dataset.md`, `performance.html` | Planned |
| **Mon 4 Jan** | Final slides, demo recording, frontend README with screenshots, viva Q&A | `slides`, `frontend/README.md`, `docs/viva_praveen.md` | Planned |

## Quick Run Commands

1. Run inverse & data verification tests:
   `.venv/bin/python -m pytest tests/test_inverse.py tests/test_inverse_data.py tests/test_inverse_fd.py tests/test_inverse_json.py -v`
2. Export live inverse alpha convergence JSON for the dashboard:
   `.venv/bin/python -c "from ml.inverse import export_inverse_json; export_inverse_json()"`
3. Run the 3D real-time dashboard:
   `cd dashboard && npm run dev`

## Notes
- All spatial coordinates and times are **normalised** (unit cube, `t` from `0` to `1`).
- `inverse_result.json` format: `{"alpha_true": 0.05, "alpha_final": x, "history": [[step, alpha], ...]}`
