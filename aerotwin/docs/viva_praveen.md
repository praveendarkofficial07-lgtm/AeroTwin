# Week 2 viva answers: the dashboard

## 1. What does the dashboard do and what is it built with?
It shows a 3D turbine blade coloured by temperature. It uses React with Vite, and Three.js through react-three-fiber and drei. It has a colour legend,
a wireframe toggle, a reset-view button, a time dropdown, and it loads the predictions from `predictions.json`.

## 2. How is the blade mesh built?
`dashboard/src/bladeGeometry.js` builds it from a NACA 0012 airfoil section: 80 points around the section and 51 rows along the span, so 4080 vertices. The chord
tapers from 1.2 to 0.7 along the span and the section twists by 0.7 radians. Neighbouring points are joined into triangles.

## 3. How does a temperature become a colour?
Each value is scaled to between 0 and 1 using the smallest and largest value over all times, then mapped from blue (cold) through cyan and yellow to red (hot).
The colour is set per vertex and interpolated across each triangle, which gives a smooth gradient. One scale for every time step keeps the frames comparable, which is why
later times look bluer: the heat really does decay.

## 4. How did you check that the gradient is smooth?
Two ways. For the demo field I measured the largest difference between neighbouring vertices: 0.078 of the range along the span and 0.014 around the section, so no hard
steps. And I looked at it and saved a screenshot (`docs/heatmap_demo.png`).

## 5. What is `mesh_vertices.json` and why is it scaled?
`dashboard/scripts/exportMesh.mjs` writes the blade vertices scaled into the unit cube, so they can be fed to a network trained on the unit cube. I used one factor for all
three axes (0.25, with offset -0.36, -2.0, -0.1397). A uniform factor keeps the shape and leaves the heat equation's coefficients unchanged, which different factors per
axis would not. The blade then fills the cube along the span, about 30% of it across the chord and 11% across the thickness. The export checks the count (4080) and
that every vertex is inside the cube.

## 6. What does `predictions.json` contain and how is it loaded?
`times` (11 values), `vertex_count` (4080) and `values[time][vertex]`, in the same vertex order as `mesh_vertices.json`. `usePredictions.js` checks the shape and the numbers.
If the file is missing, the Vite server returns the index page instead, so I detect that and show an amber message with the placeholder field instead of a blank page.

## 7. How does the time selector work?
The App keeps the chosen time index in state and gives the matching row of values to the blade. A React effect then recolours the vertices and tells Three.js the colours changed.

## 8. What does the real heatmap show, and is it a real blade result?
`export_predictions.py` evaluates my trained network at every blade vertex for 11 times. The network solves the unit-cube problem with zero faces and a sine start, so the heat is highest
mid-span and cold at the root and tip. The blade only samples that field; it is not a blade-specific temperature. The small negative values are model error. A blade-specific problem is
planned for Week 3.

## 9. How do the legend, wireframe and reset work?
The legend shows the smallest and largest value in the loaded file next to the same blue-to-red scale. Wireframe is a property of the mesh material. Reset changes a key on the canvas,
which remounts it and puts the camera back where it started.

## 10. How do you know it works?
`npm run build` passes, the export script checks the vertex count and range, and I tested the three states of the loader: missing file, valid file and broken JSON. `docs/dry_run.md`
records a run from a clean clone.

## 11. What would you improve?
A time slider that plays the heat through the blade over the 10-second window, predictions from a blade-specific problem, and a real blade mesh from CAD instead of the procedural one.
