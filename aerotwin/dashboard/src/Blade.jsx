import { useEffect, useMemo } from "react";
import * as THREE from "three";
import { buildBladeGeometry } from "./bladeGeometry";
import { applyVertexColors } from "./colorMap";

// values: one temperature per vertex (same order as mesh_vertices.json), or null for the
// placeholder field. min and max set the colour scale, so every time step uses the same one.
export default function Blade({ wireframe = false, values = null, min = 0, max = 1 }) {
  const geometry = useMemo(() => buildBladeGeometry(), []);

  useEffect(() => {
    if (!values) return;
    if (values.length !== geometry.attributes.position.count) {
      console.warn(
        `Blade: ${values.length} values for ${geometry.attributes.position.count} vertices, colours not updated`,
      );
      return;
    }
    const range = max - min || 1;
    applyVertexColors(
      geometry,
      values.map((v) => (v - min) / range),
    );
    geometry.attributes.color.needsUpdate = true;
  }, [geometry, values, min, max]);

  return (
    <mesh geometry={geometry}>
      <meshStandardMaterial
        vertexColors
        side={THREE.DoubleSide}
        roughness={0.5}
        wireframe={wireframe}
      />
    </mesh>
  );
}
