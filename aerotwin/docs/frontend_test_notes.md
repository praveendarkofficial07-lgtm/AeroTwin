# Frontend Test Notes (31 Dec 2026)

**Author:** Praveen K (`Praveen` branch)

## Scope Tested
- Blade 3D viewer (`dashboard/src/Blade3D.jsx`, `SensorMarkers.jsx`, `Legend.jsx`)
- Real-time HUD (`App.jsx`, `LiveChart.jsx`, `AlphaPanel.jsx`, `SensorInspector.jsx`)
- Data loading (`/predictions.json` and `/inverse_result.json`)

## Results
| Area | Status | Notes |
| :--- | :---: | :--- |
| 3D Blade & Wireframe | Pass | Renders 4,080 vertices cleanly; Solid/Wireframe and Reset view work. |
| 20 Sensor Markers | Pass | Aligned along the tapered blade spine; Sensors On/Off toggle works. |
| Playback & Time Slider | Pass | Play/Pause and speed selector (`0.5x`, `1x`, `2x`) sync across 11 time steps. |
| Live Heat Monitoring Chart | Pass | Max/Mean/Min curves track active `timeIndex`; clear of the Temperature legend. |
| Alpha Solver Panel | Pass | Reads `/inverse_result.json` (true `0.05000`, recovered `0.049095`, `1.81%` error) and shows a fallback message if missing. |
| Sensor Inspector | Pass | Lists `S01`–`S20` with span % and normalised `(x, y, z)` coordinates. |
| Units & Labels | Pass | All coordinates and times are normalised (unit cube, `t` in `[0, 1]`). |
| Max-Principle Alert | Pass | Live status pill flags slight negative undershoot (`-0.010` to `-0.012`) in red. |

## Follow-Ups for 1–2 Jan
- Link clicking a 3D sensor marker directly to the analytics chart (`?sensor=N`).
- Add a blue-white-red diverging color scale for the PINN-minus-FD difference view.
- Keep testing layout on narrow browser windows.
