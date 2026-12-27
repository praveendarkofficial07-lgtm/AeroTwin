import { useState } from "react";
import Blade3D from "./Blade3D";
import Legend from "./Legend";
import usePredictions from "./usePredictions";

// The real predictions come from export_predictions.py. predictions_demo.json is a fake
// field for trying the viewer without a trained model.
const PREDICTIONS_URL = "/predictions.json";

const bannerStyle = {
  position: "absolute",
  top: 16,
  left: "50%",
  transform: "translateX(-50%)",
  zIndex: 2,
  maxWidth: "40%",
  padding: "6px 12px",
  borderRadius: 6,
  fontFamily: "sans-serif",
  fontSize: 13,
  color: "#fff",
};

const BANNER_COLOURS = {
  loading: "#2a3350",
  error: "#7a4a12",
  ready: "#1f5a3a",
};

const controlBtnStyle = {
  padding: "4px 10px",
  borderRadius: 4,
  border: "1px solid rgba(255, 255, 255, 0.25)",
  background: "rgba(255, 255, 255, 0.08)",
  color: "#fff",
  fontFamily: "sans-serif",
  fontSize: 12,
  cursor: "pointer",
};

export default function App() {
  const { status, data, error } = usePredictions(PREDICTIONS_URL);
  const [timeIndex, setTimeIndex] = useState(0);
  const [showSensors, setShowSensors] = useState(true);

  let message = "Loading predictions...";
  if (status === "error") {
    message = `Could not load predictions: ${error}. Showing the placeholder field.`;
  } else if (status === "ready") {
    message = `Predictions loaded from ${PREDICTIONS_URL}: ${data.times.length} times, ${data.vertexCount} vertices`;
  }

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
        <small>
          Turbine blade digital twin {data ? "(PINN predictions)" : "(placeholder thermal field)"}
        </small>
      </div>
      <div style={{ ...bannerStyle, background: BANNER_COLOURS[status] }}>{message}</div>
      {data && (
        <div
          style={{
            position: "absolute",
            right: 20,
            bottom: 24,
            zIndex: 2,
            display: "flex",
            alignItems: "center",
            gap: 10,
            padding: "8px 12px",
            borderRadius: 6,
            background: "rgba(15, 20, 28, 0.85)",
            border: "1px solid rgba(255, 255, 255, 0.14)",
            color: "#fff",
            fontFamily: "sans-serif",
            fontSize: 13,
          }}
        >
          <button
            type="button"
            onClick={() => setShowSensors((prev) => !prev)}
            style={controlBtnStyle}
          >
            {showSensors ? "Hide Sensors" : "Show Sensors"}
          </button>
          <label htmlFor="time-slider" style={{ opacity: 0.75 }}>
            Time
          </label>
          <input
            id="time-slider"
            type="range"
            min={0}
            max={data.times.length - 1}
            step={1}
            value={timeIndex}
            onChange={(e) => setTimeIndex(Number(e.target.value))}
            style={{
              width: 140,
              accentColor: "#fff",
              cursor: "pointer",
            }}
          />
          <span
            style={{
              minWidth: 50,
              textAlign: "right",
              fontVariantNumeric: "tabular-nums",
            }}
          >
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
