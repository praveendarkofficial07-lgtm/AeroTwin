import { useEffect, useMemo, useState } from "react";
import Blade3D from "./Blade3D";
import Legend from "./Legend";
import LiveChart from "./components/LiveChart";
import AlphaPanel from "./components/AlphaPanel";
import SensorInspector from "./components/SensorInspector";
import usePredictions from "./usePredictions";

const PREDICTIONS_URL = "/predictions.json";

const pillBtnStyle = (active) => ({
  padding: "5px 12px",
  borderRadius: 999,
  border: active ? "1px solid #fff" : "1px solid rgba(255, 255, 255, 0.22)",
  background: active ? "#fff" : "rgba(255, 255, 255, 0.06)",
  color: active ? "#000" : "#fff",
  fontFamily: "system-ui, -apple-system, sans-serif",
  fontSize: 12,
  fontWeight: active ? 600 : 500,
  cursor: "pointer",
  transition: "all 0.15s ease",
});

const statusPillStyle = (ok) => ({
  display: "inline-flex",
  alignItems: "center",
  gap: 6,
  padding: "4px 10px",
  borderRadius: 999,
  fontFamily: "system-ui, -apple-system, sans-serif",
  fontSize: 11,
  fontWeight: 600,
  background: ok ? "rgba(34, 197, 94, 0.14)" : "rgba(239, 68, 68, 0.16)",
  border: `1px solid ${ok ? "rgba(34, 197, 94, 0.55)" : "rgba(239, 68, 68, 0.6)"}`,
  color: ok ? "#4ade80" : "#f87171",
});

export default function App() {
  const { status, data, error } = usePredictions(PREDICTIONS_URL);
  const [timeIndex, setTimeIndex] = useState(0);
  const [showSensors, setShowSensors] = useState(true);
  const [showChart, setShowChart] = useState(false);
  const [showAlpha, setShowAlpha] = useState(false);
  const [showInspector, setShowInspector] = useState(false);
  const [isPlaying, setIsPlaying] = useState(false);
  const [speed, setSpeed] = useState(1);

  const numSteps = data ? data.times.length : 0;

  useEffect(() => {
    if (!isPlaying || numSteps <= 1) return;
    const intervalMs = Math.max(120, Math.round(1000 / speed));
    const timer = setInterval(() => {
      setTimeIndex((prev) => (prev + 1) % numSteps);
    }, intervalMs);
    return () => clearInterval(timer);
  }, [isPlaying, speed, numSteps]);

  const currentStats = useMemo(() => {
    if (!data || !data.values || !data.values[timeIndex]) return null;
    const vals = data.values[timeIndex];
    let min = Infinity;
    let max = -Infinity;
    for (let i = 0; i < vals.length; i++) {
      if (vals[i] < min) min = vals[i];
      if (vals[i] > max) max = vals[i];
    }
    return { min, max, ok: min >= 0 };
  }, [data, timeIndex]);

  return (
    <div style={{ width: "100vw", height: "100vh", background: "#05070a", overflow: "hidden" }}>
      {/* Top-left Brand */}
      <div
        style={{
          position: "absolute",
          top: 16,
          left: 20,
          color: "#fff",
          zIndex: 2,
          fontFamily: "system-ui, -apple-system, sans-serif",
        }}
      >
        <h2 style={{ margin: 0, fontSize: 19, letterSpacing: "0.02em" }}>AeroTwin</h2>
        <small style={{ opacity: 0.7 }}>
          Turbine blade digital twin {data ? "(PINN real-time view)" : "(placeholder field)"}
        </small>
      </div>

      {/* Top-center Live Physics Status Strip */}
      <div
        style={{
          position: "absolute",
          top: 16,
          left: "50%",
          transform: "translateX(-50%)",
          zIndex: 2,
          display: "flex",
          alignItems: "center",
          gap: 8,
          padding: "5px 10px",
          borderRadius: 999,
          background: "rgba(10, 12, 16, 0.85)",
          border: "1px solid rgba(255, 255, 255, 0.14)",
          backdropFilter: "blur(8px)",
        }}
      >
        <span style={statusPillStyle(status === "ready")}>
          ● {status === "ready" ? `${data.vertexCount} vertices` : status === "error" ? `Error: ${error}` : "Loading"}
        </span>
        <span style={statusPillStyle(showSensors)}>
          ● {showSensors ? "20 Sensors On" : "Sensors Hidden"}
        </span>
        {currentStats && (
          <>
            <span style={statusPillStyle(currentStats.ok)}>
              ● {currentStats.ok ? "Max Principle OK" : `Undershoot (${currentStats.min.toFixed(3)})`}
            </span>
            <span
              style={{
                padding: "4px 10px",
                borderRadius: 999,
                fontSize: 11,
                fontFamily: "system-ui, -apple-system, sans-serif",
                fontVariantNumeric: "tabular-nums",
                color: "#fff",
                background: "rgba(255, 255, 255, 0.08)",
              }}
            >
              Peak T: <strong>{currentStats.max.toFixed(3)}</strong>
            </span>
          </>
        )}
      </div>

      {/* Optional Panels */}
      {showAlpha && <AlphaPanel />}
      {showInspector && <SensorInspector onClose={() => setShowInspector(false)} />}
      {showChart && data && (
        <LiveChart data={data} timeIndex={timeIndex} onClose={() => setShowChart(false)} />
      )}

      {/* Bottom Floating Control Dock */}
      {data && (
        <div
          style={{
            position: "absolute",
            right: 20,
            bottom: 20,
            zIndex: 2,
            display: "flex",
            alignItems: "center",
            gap: 8,
            padding: "8px 14px",
            borderRadius: 999,
            background: "rgba(10, 12, 16, 0.90)",
            border: "1px solid rgba(255, 255, 255, 0.15)",
            backdropFilter: "blur(10px)",
            color: "#fff",
            fontFamily: "system-ui, -apple-system, sans-serif",
            fontSize: 12,
          }}
        >
          <button type="button" onClick={() => setShowChart((v) => !v)} style={pillBtnStyle(showChart)}>
            Live Chart
          </button>
          <button type="button" onClick={() => setShowAlpha((v) => !v)} style={pillBtnStyle(showAlpha)}>
            Alpha Solver
          </button>
          <button type="button" onClick={() => setShowInspector((v) => !v)} style={pillBtnStyle(showInspector)}>
            Sensors Info
          </button>
          <button type="button" onClick={() => setShowSensors((v) => !v)} style={pillBtnStyle(showSensors)}>
            {showSensors ? "Sensors On" : "Sensors Off"}
          </button>
          <span style={{ width: 1, height: 18, background: "rgba(255,255,255,0.16)" }} />
          <button type="button" onClick={() => setIsPlaying((v) => !v)} style={pillBtnStyle(isPlaying)}>
            {isPlaying ? "Pause" : "Play"}
          </button>
          <select
            aria-label="Playback speed"
            value={speed}
            onChange={(e) => setSpeed(Number(e.target.value))}
            style={{
              ...pillBtnStyle(false),
              background: "rgba(15, 18, 24, 0.95)",
              padding: "4px 8px",
            }}
          >
            <option value={0.5}>0.5x</option>
            <option value={1}>1x</option>
            <option value={2}>2x</option>
          </select>
          <input
            id="time-slider"
            type="range"
            min={0}
            max={data.times.length - 1}
            step={1}
            value={timeIndex}
            onChange={(e) => {
              setIsPlaying(false);
              setTimeIndex(Number(e.target.value));
            }}
            style={{ width: 120, accentColor: "#fff", cursor: "pointer" }}
          />
          <span style={{ minWidth: 46, textAlign: "right", fontVariantNumeric: "tabular-nums" }}>
            t = {Number(data.times[timeIndex]).toFixed(1)}
          </span>
        </div>
      )}

      <Legend
        min={data ? data.min : 0}
        max={data ? data.max : 1}
        title={data ? "Temperature" : "Relative temperature"}
      />
      <Blade3D
        values={data ? data.values[timeIndex] : null}
        min={data ? data.min : 0}
        max={data ? data.max : 1}
        showSensors={showSensors}
      />
    </div>
  );
}
