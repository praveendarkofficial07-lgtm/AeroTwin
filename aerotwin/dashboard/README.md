# AeroTwin Dashboard

Interactive 3D viewer for the AeroTwin turbine blade digital twin. It renders a
procedurally generated blade and colours it by temperature. The colours are a
placeholder field for now; later weeks replace them with PINN predictions.

![AeroTwin viewer](../docs/viewer.png)


## Run it

Requires a recent Node.js (version 20 or newer).

```bash
cd dashboard
npm install
npm run dev
```

Open http://localhost:5173/ in your browser.

## Controls

- Drag with the mouse to rotate, scroll to zoom.
- **Wireframe / Solid** toggles the mesh view.
- **Reset view** returns the camera to its starting position.

## Code layout

| File | Role |
|---|---|
| `src/main.jsx` | App entry point |
| `src/App.jsx` | Page layout and title |
| `src/Blade3D.jsx` | Canvas, lights, orbit controls and the two buttons |
| `src/Blade.jsx` | The blade mesh component |
| `src/bladeGeometry.js` | Builds the blade geometry and temperature colour map |

## How the blade is built

The cross-section is a NACA 0012 airfoil. It is swept along the span, tapering
(the chord shrinks toward the tip) and twisting, and each vertex gets a colour from a
temperature function. `buildBladeGeometry` accepts that function as an argument, so
PINN predictions can be plugged in without changing the rendering code.

## Mesh export

`public/mesh_vertices.json` holds the blade vertices scaled to the unit cube, for the
PINN. Regenerate it with `npm run export-mesh`.

- Vertex count: 4080 (51 rows along the span x 80 points per row).
- Order: row by row, `index = row * 80 + point`, the same order as the mesh in `src/bladeGeometry.js`.
- Scaling: `scaled = (original - offset) * factor`. One factor is used on all three axes so the blade shape is not distorted.
- Scale factor: 0.25
- Offset (x, y, z): -0.3600, -2.0000, -0.1397
- Original extent (x, y, z): 1.2000, 4.0000, 0.4561
- Scaled extent (x, y, z): 0.3000, 1.0000, 0.1140
- Axes: x is the chord direction, y is the span (blade axis), z is the thickness.
- The blade fills the cube fully along the span (y) and only part of it in x and z.

## Predictions

The viewer loads `public/predictions.json` and colours the blade with it. Use the Time
dropdown to step through the 11 time steps (t = 0.0 to 1.0).

- Regenerate it from the project folder with `python export_predictions.py`. It evaluates
  the trained PINN (`models/pinn_3d.pt`) at every vertex of `public/mesh_vertices.json`.
- Format: `times` (11 values), `vertex_count` (4080) and `values[time][vertex]`, with the
  vertices in the same order as `mesh_vertices.json`.
- The colour scale runs from the smallest to the largest value over all times, so the
  blade really does cool as t grows. The legend shows that range.
- The PINN solves a heat problem on the unit cube with zero temperature on every face,
  so the blade is hottest around mid-span and cold at the root and tip. A blade-specific
  problem is planned for Week 3. Small negative values are model error.
- `public/predictions_demo.json` is a made-up field for trying the viewer without a model.

![PINN heatmap on the blade](../docs/heatmap_real.png)

## Status and next steps

- Done: blade mesh, lighting, rotation, zoom, wireframe, reset view, colour legend,
  time selector, and the real PINN heatmap.
- Next: a time slider that plays the heat through the blade, and predictions from a
  blade-specific problem.
