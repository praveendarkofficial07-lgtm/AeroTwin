// Export the blade mesh vertices, scaled to the unit cube, to public/mesh_vertices.json.
// Run from the dashboard folder:  node scripts/exportMesh.mjs
import { mkdirSync, writeFileSync } from "node:fs";
import { dirname, resolve } from "node:path";
import { fileURLToPath } from "node:url";

import { buildBladeGeometry, NU, NV } from "../src/bladeGeometry.js";

const here = dirname(fileURLToPath(import.meta.url));
const outPath = resolve(here, "../public/mesh_vertices.json");

const geometry = buildBladeGeometry();
const raw = geometry.attributes.position.array; // x, y, z for every vertex
const count = raw.length / 3;

// Bounding box of the original blade
const min = [Infinity, Infinity, Infinity];
const max = [-Infinity, -Infinity, -Infinity];
for (let i = 0; i < count; i++) {
  for (let k = 0; k < 3; k++) {
    const v = raw[3 * i + k];
    if (v < min[k]) min[k] = v;
    if (v > max[k]) max[k] = v;
  }
}
const extent = max.map((m, k) => m - min[k]);
// One factor for all three axes keeps the blade shape (and the physics) unchanged.
const factor = 1 / Math.max(...extent);

const round = (v) => Math.round(v * 1e6) / 1e6;
const vertices = [];
for (let i = 0; i < count; i++) {
  vertices.push([0, 1, 2].map((k) => round((raw[3 * i + k] - min[k]) * factor)));
}

// Checks: the count must match the mesh layout and every vertex must lie in the cube
const expected = (NV + 1) * NU;
if (count !== expected) throw new Error(`vertex count ${count}, expected ${expected}`);
for (const v of vertices) {
  for (const c of v) {
    if (c < 0 || c > 1) throw new Error("a vertex lies outside the unit cube");
  }
}

const out = {
  description: "Blade mesh vertices scaled to the unit cube [0, 1]^3",
  axes: "x = chord direction, y = span (blade axis), z = thickness (scene axes)",
  vertex_count: count,
  layout: {
    rows_along_span: NV + 1,
    points_per_row: NU,
    order: "row by row: index = row * points_per_row + point",
  },
  scale: {
    formula: "scaled = (original - offset) * factor, same factor on every axis",
    factor,
    offset: min,
    original_extent: extent,
    scaled_extent: extent.map((e) => e * factor),
  },
  vertices,
};

mkdirSync(dirname(outPath), { recursive: true });
writeFileSync(outPath, JSON.stringify(out));
console.log(`vertices: ${count} (expected ${expected})`);
console.log(`scale factor: ${factor}`);
console.log(`offset: ${min.map((v) => v.toFixed(4)).join(", ")}`);
console.log(`original extent: ${extent.map((v) => v.toFixed(4)).join(", ")}`);
console.log(`scaled extent: ${extent.map((e) => (e * factor).toFixed(4)).join(", ")}`);
console.log(`saved ${outPath}`);
