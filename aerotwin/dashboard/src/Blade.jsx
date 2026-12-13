import { useMemo } from "react";
import * as THREE from "three";
import { buildBladeGeometry } from "./bladeGeometry";

export default function Blade({ wireframe = false }) {
    const geometry = useMemo(() => buildBladeGeometry(), []);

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