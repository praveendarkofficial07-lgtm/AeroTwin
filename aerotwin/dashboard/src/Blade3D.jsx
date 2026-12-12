import { Canvas } from "@react-three/fiber";
import { OrbitControls } from "@react-three/drei";
import Blade from "./Blade";

export default function Blade3D() {
    return (
        <Canvas camera={{ position: [3, 1.5, 4], fov: 45 }}>
            <ambientLight intensity={0.5} />
            <directionalLight position={[5, 5, 5]} intensity={1.2} />
            <directionalLight position={[-5, -2, -3]} intensity={0.5} />
            <Blade />
            <OrbitControls enableDamping />
        </Canvas>
    );
}