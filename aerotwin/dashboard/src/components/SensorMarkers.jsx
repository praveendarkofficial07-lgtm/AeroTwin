import React from "react";

/**
 * Renders 20 sensor markers on the turbine blade using the same
 * normalised coordinate scaling [0, 1]^3 -> centered [-0.5, 0.5]^3.
 *
 * Props:
 *   sensors: Array<{ id?: string, xyz: [number, number, number] }>
 *   visible: boolean
 *   scale: number (optional multiplier matching mesh export)
 */
export default function SensorMarkers({ sensors = [], visible = true, scale = 1 }) {
  if (!visible || !sensors.length) return null;

  return (
    <group name="sensor-markers">
      {sensors.map((s, idx) => {
        const [x, y, z] = s.xyz || [0.5, 0.5, 0.5];
        return (
          <mesh
            key={s.id || `S${String(idx + 1).padStart(2, "0")}`}
            position={[(x - 0.5) * scale, (y - 0.5) * scale, (z - 0.5) * scale]}
          >
            <sphereGeometry args={[0.02 * scale, 12, 12]} />
            <meshStandardMaterial color="#00e5ff" emissive="#006677" />
          </mesh>
        );
      })}
    </group>
  );
}
