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

## Status and next steps

- Done: blade mesh, lighting, rotation, zoom, wireframe, reset view.
- Next: colour the mesh with real PINN output, and add a time slider to play the
  heat propagating through the blade.
