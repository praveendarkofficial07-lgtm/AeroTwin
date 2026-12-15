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
      <div
        style={{
          position: "absolute",
          left: 20,
          bottom: 24,
          zIndex: 2,
          color: "#fff",
          fontFamily: "sans-serif",
          fontSize: 13,
          display: "flex",
          alignItems: "stretch",
          gap: 8,
        }}
      >
        <div
          style={{
            width: 14,
            height: 140,
            borderRadius: 3,
            background:
              "linear-gradient(to top, #0000ff 0%, #00ffff 33%, #ffff00 66%, #ff0000 100%)",
          }}
        />
        <div
          style={{
            display: "flex",
            flexDirection: "column",
            justifyContent: "space-between",
          }}
        >
          <span>Hot</span>
          <span>Relative temperature</span>
          <span>Cold</span>
        </div>
      </div>
      <Blade3D />
    </div>
  );
}