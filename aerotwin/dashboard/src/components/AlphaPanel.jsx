import { useEffect, useState } from "react";

const panelStyle = {
  position: "absolute",
  top: 84,
  left: 20,
  zIndex: 3,
  width: 240,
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

export default function AlphaPanel({ url = "/inverse_result.json" }) {
  const [data, setData] = useState(null);
  const [missing, setMissing] = useState(false);

  useEffect(() => {
    let active = true;
    fetch(url)
      .then((res) => {
        if (!res.ok) throw new Error(`HTTP ${res.status}`);
        return res.json();
      })
      .then((json) => {
        if (active) {
          setData(json);
          setMissing(false);
        }
      })
      .catch(() => {
        if (active) setMissing(true);
      });
    return () => {
      active = false;
    };
  }, [url]);

  if (missing) {
    return (
      <div style={panelStyle}>
        <div style={{ fontWeight: 600, marginBottom: 4 }}>Recovered alpha</div>
        <div style={{ opacity: 0.75 }}>
          <code>inverse_result.json</code> not found in <code>public/</code>.
        </div>
      </div>
    );
  }

  if (!data) {
    return (
      <div style={panelStyle}>
        <div style={{ opacity: 0.75 }}>Loading alpha results...</div>
      </div>
    );
  }

  const history = Array.isArray(data.history) ? data.history : [];
  const trueA = Number(data.alpha_true ?? 0.05);
  const finalA = Number(data.alpha_final ?? (history.length ? history[history.length - 1][1] : 0));
  const relErr = trueA > 0 ? Math.abs(finalA - trueA) / trueA : 0;

  const width = 212;
  const height = 70;
  const maxStep = history.length ? Math.max(...history.map((h) => h[0]), 1) : 1;
  const allVals = [...history.map((h) => h[1]), trueA];
  const minVal = Math.min(...allVals);
  const maxVal = Math.max(...allVals);
  const span = Math.max(maxVal - minVal, 1e-6);

  const toX = (step) => (step / maxStep) * width;
  const toY = (val) => height - ((val - minVal) / span) * (height - 10) - 5;
  const points = history.map(([s, a]) => `${toX(s).toFixed(1)},${toY(a).toFixed(1)}`).join(" ");
  const trueY = toY(trueA);

  return (
    <div style={panelStyle}>
      <div style={{ fontWeight: 600, marginBottom: 6 }}>Recovered alpha (normalised)</div>
      <div style={{ display: "flex", justifyContent: "space-between", marginBottom: 2 }}>
        <span style={{ opacity: 0.75 }}>True</span>
        <span>{trueA.toFixed(5)}</span>
      </div>
      <div style={{ display: "flex", justifyContent: "space-between", marginBottom: 2 }}>
        <span style={{ opacity: 0.75 }}>Recovered</span>
        <span>{finalA.toFixed(5)}</span>
      </div>
      <div style={{ display: "flex", justifyContent: "space-between", marginBottom: 8 }}>
        <span style={{ opacity: 0.75 }}>Rel. error</span>
        <span>{(relErr * 100).toFixed(2)}%</span>
      </div>
      {history.length > 1 && (
        <svg width={width} height={height} style={{ display: "block", background: "rgba(255,255,255,0.04)", borderRadius: 6 }}>
          <line x1={0} y1={trueY} x2={width} y2={trueY} stroke="#22c55e" strokeDasharray="4 3" strokeWidth={1} />
          <polyline fill="none" stroke="#38bdf8" strokeWidth={2} points={points} />
        </svg>
      )}
    </div>
  );
}
