# Week 3 Summary (26–30 Dec 2026) — Inverse Problem & Real-Time HUD

## Deliverables Completed
1. **Inverse PINN Solver (`ml/inverse.py`, `tests/test_inverse.py`)**
   - Parameterized thermal diffusivity with trainable `log_alpha` (`alpha = exp(log_alpha) > 0`).
   - Verified convergence within 5% from both `init_alpha = 0.02` (`0.04872`, `2.56%` error) and `init_alpha = 0.20` (`0.05009`, `0.18%` error).
   - Added `run_on_sensor_data()` (15 train / 5 held-out sensors) and `export_inverse_json()` writing `dashboard/public/inverse_result.json` (`0.049095`, `1.81%` error).

2. **Hidden-Alpha Sensor Datasets (`data/make_inverse_data.py`, `tests/test_inverse_data.py`)**
   - Generated 9 `.npz` datasets covering `alpha` in `{0.03, 0.05, 0.08}` and noise `{0%, 2%, 5%}` (9/9 pytest checks passed).

3. **Noise & Sensor-Count Study + Classical FD Baseline (`ml/inverse_study.py`, `ml/inverse_fd.py`, `docs/inverse_vs_fd.md`)**
   - Evaluated `20, 10, 5` sensors × `0%, 2%, 5%` noise for both PINN (`0.39%–2.30%` error in ~`18s`) and SciPy FD least-squares (`0.00%–0.76%` error in `<0.01s`).

4. **Real-Time 3D Dashboard HUD (`dashboard/src/`)**
   - Added 20 aligned cyan blade sensor markers (`SensorMarkers.jsx`), Play/Pause + speed controls (`0.5x/1x/2x`), live physics status pills (vertices, sensors, max-principle undershoot alert, peak `T`), `LiveChart.jsx` (Max/Mean/Min heat graph), `AlphaPanel.jsx` (live convergence SVG chart), and `SensorInspector.jsx` (`S01`–`S20`).

## Verification
- `pytest` inverse & data suite passed.
- `dashboard` production build (`npm run build`) passed with live `/predictions.json` and `/inverse_result.json`.
