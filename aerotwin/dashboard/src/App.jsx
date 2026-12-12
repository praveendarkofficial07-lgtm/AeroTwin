import Blade3D from "./Blade3D";

export default function App() {
  return (
    <div style={{ width: "100vw", height: "100vh", background: "#0b0f17" }}>
      <div
        style={{
          position: "absolute",
          top: 16,
          left: 20,
          color: "#fff",
          zIndex: 1,
          fontFamily: "sans-serif",
        }}
      >
        <h2 style={{ margin: 0 }}>AeroTwin</h2>
        <small>Turbine blade digital twin (placeholder thermal field)</small>
      </div>
      <Blade3D />
    </div>
  );
}