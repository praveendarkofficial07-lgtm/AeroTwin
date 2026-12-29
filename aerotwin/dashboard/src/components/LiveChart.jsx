import { useMemo } from "react";

const panelStyle = {
  position: "absolute",
  left: 124,
  bottom: 80,
  zIndex: 3,
  width: 340,
  padding: "12px 14px",
  borderRadius: 14,
  background: "rgba(10, 12, 16, 0.90)",
  border: "1px solid rgba(255, 255, 255, 0.14)",
  backdropFilter: "blur(10px)",
  color: "#fff",
  fontFamily: "system-ui, -apple-system, sans-serif",
  fontSize: 12,
  boxShadow: "0 12px 32px rgba(0, 0, 0, 0.45)",
};

export default function LiveChart({ data, timeIndex, onClose }) {
  const stats = useMemo(() => {
    if (!data || !data.values || !data.times) return null;
    const rows = data.times.map((t, i) => {
      const vals = data.values[i] || [];
      let min = Infinity;
      let max = -Infinity;
      let sum = 0;
      for (let j = 0; j < vals.length; j++) {
        const v = vals[j];
        if (v < min) min = v;
        if (v > max) max = v;
        sum += v;
      }
      const mean = vals.length ? sum / vals.length : 0;
      return { t: Number(t), min, mean, max };
    });

    const gMin = Math.min(...rows.map((r) => r.min), 0);
    const gMax = Math.max(...rows.map((r) => r.max), 0.01);
    return { rows, gMin, gMax };
  }, [data]);

  if (!stats) return null;

  const { rows, gMin, gMax } = stats;
  const W = 312;
  const H = 110;
  const span = Math.max(gMax - gMin, 1e-6);

  const toX = (idx) => (rows.length > 1 ? (idx / (rows.length - 1)) * W : W / 2);
  const toY = (val) => H - ((val - gMin) / span) * (H - 16) - 8;

  const linePath = (key) =>
    rows.map((r, i) => `${toX(i).toFixed(1)},${toY(r[key]).toFixed(1)}`).join(" ");

  const cur = rows[timeIndex] || rows[0];
  const curX = toX(timeIndex);
  const zeroY = toY(0);
  const violatesMaxPrinciple = cur.min < 0;

  return (
    <div style={panelStyle}>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 8 }}>
        <span style={{ fontWeight: 600, letterSpacing: "0.02em" }}>Live Heat Monitoring</span>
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

      <div style={{ display: "flex", justifyContent: "space-between", marginBottom: 8, fontVariantNumeric: "tabular-nums" }}>
        <span><span style={{ color: "#ef4444" }}>●</span> Max: <strong>{cur.max.toFixed(3)}</strong></span>
        <span><span style={{ color: "#f8fafc" }}>●</span> Mean: <strong>{cur.mean.toFixed(3)}</strong></span>
        <span>
          <span style={{ color: violatesMaxPrinciple ? "#ef4444" : "#22c55e" }}>●</span> Min:{" "}
          <strong>{cur.min.toFixed(3)}</strong>
        </span>
      </div>

      <svg width={W} height={H} style={{ display: "block", background: "rgba(255,255,255,0.03)", borderRadius: 8 }}>
        {/* Zero reference line */}
        <line x1={0} y1={zeroY} x2={W} y2={zeroY} stroke="rgba(255,255,255,0.2)" strokeDasharray="4 4" strokeWidth={1} />
        {/* Max / Mean / Min curves */}
        <polyline fill="none" stroke="#ef4444" strokeWidth={2} points={linePath("max")} />
        <polyline fill="none" stroke="#f8fafc" strokeWidth={1.6} points={linePath("mean")} />
        <polyline fill="none" stroke={violatesMaxPrinciple ? "#f97316" : "#22c55e"} strokeWidth={1.6} points={linePath("min")} />
        {/* Live time cursor */}
        <line x1={curX} y1={0} x2={curX} y2={H} stroke="#38bdf8" strokeWidth={1.5} />
        <circle cx={curX} cy={toY(cur.max)} r={3.5} fill="#ef4444" />
        <circle cx={curX} cy={toY(cur.mean)} r={3} fill="#f8fafc" />
        <circle cx={curX} cy={toY(cur.min)} r={3} fill={violatesMaxPrinciple ? "#f97316" : "#22c55e"} />
      </svg>

      <div style={{ display: "flex", justifyContent: "space-between", marginTop: 6, opacity: 0.7, fontSize: 11 }}>
        <span>t = {rows[0].t.toFixed(1)}</span>
        <span>Active: t = {cur.t.toFixed(1)}</span>
        <span>t = {rows[rows.length - 1].t.toFixed(1)}</span>
      </div>
    </div>
  );
}
