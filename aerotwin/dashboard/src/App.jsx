import { Canvas } from "@react-three/fiber";
import { OrbitControls } from "@react-three/drei";
import Blade from "./Blade";

export default function App() {
  return (
    <div style={{ width: "100vw", height: "100vh", background: "#0b0f17" }}>
      <div style={{ position: "absolute", top: 16, left: 20, color: "#fff", zIndex: 1, fontFamily: "sans-serif" }}>
        <h2 style={{ margin: 0 }}>AeroTwin</h2>
        <small>Turbine blade digital twin (placeholder thermal field)</small>
      </div>
      <Canvas camera={{ position: [3, 1.5, 4], fov: 45 }}>
        <ambientLight intensity={0.6} />
        <directionalLight position={[5, 5, 5]} intensity={1.2} />
        <Blade />
        <OrbitControls />
      </Canvas>
    </div>
  );
}