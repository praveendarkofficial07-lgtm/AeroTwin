import { useState } from "react";

const panelStyle = {
  position: "absolute",
  top: 84,
  right: 20,
  zIndex: 3,
  width: 245,
  padding: "12px 14px",
  borderRadius: 14,
  background: "rgba(10, 12, 16, 0.90)",
  border: "1px solid rgba(255, 255, 255, 0.14)",
  backdropFilter: "blur(10px)",
  boxShadow: "0 12px 32px rgba(0, 0, 0, 0.45)",
  color: "#fff",
  fontFamily: "system-ui, -apple-system, sans-serif",
  fontSize: 12,
};

const SENSORS = Array.from({ length: 20 }, (_, i) => {
  const t = i / 19;
  const halfWidth = 0.08 * (1 - 0.5 * t);
  const xOffset = (i % 2 === 0 ? -1 : 1) * halfWidth * 0.5;
  return {
    id: `S${String(i + 1).padStart(2, "0")}`,
    x: (0.5 + xOffset).toFixed(3),
    y: (0.08 + 0.84 * t).toFixed(3),
    z: "0.500",
    spanPct: Math.round(t * 100),
  };
});

export default function SensorInspector({ onClose }) {
  const [selectedIdx, setSelectedIdx] = useState(0);
  const s = SENSORS[selectedIdx];

  return (
    <div style={panelStyle}>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 8 }}>
        <span style={{ fontWeight: 600 }}>Sensor Inspector</span>
        <button
          type="button"
          onClick={onClose}
          style={{
            background: "transparent",
            border: "1px solid rgba(255,255,255,0.2)",
            borderRadius: 999,
            color: "#fff",
            fontSize: 11,
            padding: "2px 8px",
            cursor: "pointer",
          }}
        >
          Close
        </button>
      </div>

      <label style={{ display: "block", opacity: 0.7, fontSize: 11, marginBottom: 4 }}>
        Select sensor (20 active)
      </label>
      <select
        value={selectedIdx}
        onChange={(e) => setSelectedIdx(Number(e.target.value))}
        style={{
          width: "100%",
          padding: "5px 8px",
          borderRadius: 8,
          border: "1px solid rgba(255,255,255,0.2)",
          background: "rgba(18, 22, 30, 0.95)",
          color: "#fff",
          fontSize: 12,
          marginBottom: 10,
        }}
      >
        {SENSORS.map((item, idx) => (
          <option key={item.id} value={idx}>
            {item.id} — {item.spanPct}% blade span
          </option>
        ))}
      </select>

      <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 6, fontVariantNumeric: "tabular-nums" }}>
        <div style={{ background: "rgba(255,255,255,0.04)", padding: "6px 8px", borderRadius: 8 }}>
          <div style={{ opacity: 0.65, fontSize: 10 }}>ID</div>
          <div style={{ fontWeight: 600, color: "#38bdf8" }}>{s.id}</div>
        </div>
        <div style={{ background: "rgba(255,255,255,0.04)", padding: "6px 8px", borderRadius: 8 }}>
          <div style={{ opacity: 0.65, fontSize: 10 }}>Span</div>
          <div style={{ fontWeight: 600 }}>{s.spanPct}%</div>
        </div>
        <div style={{ background: "rgba(255,255,255,0.04)", padding: "6px 8px", borderRadius: 8, gridColumn: "span 2" }}>
          <div style={{ opacity: 0.65, fontSize: 10 }}>Normalised (x, y, z)</div>
          <div style={{ fontWeight: 600 }}>({s.x}, {s.y}, {s.z})</div>
        </div>
      </div>
    </div>
  );
}
