import { useState } from "react";
import { Canvas } from "@react-three/fiber";
import { OrbitControls } from "@react-three/drei";
import Blade from "./Blade";
import SensorMarkers from "./components/SensorMarkers";

const buttonStyle = {
    padding: "8px 14px",
    background: "#1b2333",
    color: "#fff",
    border: "1px solid #3a4560",
    borderRadius: 6,
    cursor: "pointer",
    fontFamily: "sans-serif",
    fontSize: 14,
};

// 20 deterministic sensor positions along the blade spine (tapered bottom to top)
const DEFAULT_SENSORS = Array.from({ length: 20 }, (_, i) => {
    const t = i / 19; // 0 = base, 1 = tip
    const halfWidth = 0.08 * (1 - 0.5 * t);
    const xOffset = (i % 2 === 0 ? -1 : 1) * halfWidth * 0.5;
    return {
        id: `S${String(i + 1).padStart(2, "0")}`,
        xyz: [
            0.5 + xOffset,
            0.08 + 0.84 * t,
            0.5,
        ],
    };
});

export default function Blade3D({ values = null, min = 0, max = 1, showSensors = true, sensors = DEFAULT_SENSORS }) {
    const [wireframe, setWireframe] = useState(false);
    const [viewKey, setViewKey] = useState(0);

    return (
        <div style={{ position: "relative", width: "100%", height: "100%" }}>
            <div
                style={{
                    position: "absolute",
                    top: 16,
                    right: 20,
                    zIndex: 2,
                    display: "flex",
                    gap: 8,
                }}
            >
                <button style={buttonStyle} onClick={() => setWireframe((w) => !w)}>
                    {wireframe ? "Solid" : "Wireframe"}
                </button>
                <button style={buttonStyle} onClick={() => setViewKey((k) => k + 1)}>
                    Reset view
                </button>
            </div>
            <Canvas key={viewKey} camera={{ position: [3, 1.5, 4], fov: 45 }}>
                <ambientLight intensity={0.5} />
                <directionalLight position={[5, 5, 5]} intensity={1.2} />
                <directionalLight position={[-5, -2, -3]} intensity={0.5} />
                <Blade wireframe={wireframe} values={values} min={min} max={max} />
                <SensorMarkers sensors={sensors} visible={showSensors} scale={3} />
                <gridHelper args={[10, 20, "#2f3f66", "#1b2640"]} position={[0, -2, 0]} />
                <OrbitControls enableDamping />
            </Canvas>
        </div>
    );
}
