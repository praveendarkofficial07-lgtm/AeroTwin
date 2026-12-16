import * as THREE from "three";

// Map a scalar to an [r, g, b] triple (each 0 to 1) on a
// blue -> cyan -> yellow -> red scale. min maps to blue, max maps to red.
export function scalarToRGB(value, min = 0, max = 1) {
  const span = max - min;
  const t = span === 0 ? 0 : Math.min(1, Math.max(0, (value - min) / span));
  if (t < 0.33) return [0, t * 3, 1];
  if (t < 0.66) return [(t - 0.33) * 3, 1, 1 - (t - 0.33) * 3];
  return [1, 1 - (t - 0.66) * 3, 0];
}

// Same mapping, returned as a THREE.Color.
export function scalarToColor(value, min = 0, max = 1) {
  const [r, g, b] = scalarToRGB(value, min, max);
  return new THREE.Color(r, g, b);
}

// Write one colour per vertex into geometry's "color" attribute.
// values[i] is the scalar for vertex i.
export function applyVertexColors(geometry, values, min = 0, max = 1) {
  const colors = new Float32Array(values.length * 3);
  values.forEach((v, i) => {
    const [r, g, b] = scalarToRGB(v, min, max);
    colors[3 * i] = r;
    colors[3 * i + 1] = g;
    colors[3 * i + 2] = b;
  });
  geometry.setAttribute("color", new THREE.Float32BufferAttribute(colors, 3));
}
