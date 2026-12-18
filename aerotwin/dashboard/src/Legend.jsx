const GRADIENT =
  "linear-gradient(to top, #0000ff 0%, #00ffff 33%, #ffff00 66%, #ff0000 100%)";

const format = (v) => Number(v).toFixed(2);

export default function Legend({ min = 0, max = 1, title = "Relative temperature" }) {
  return (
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
      <div style={{ width: 14, height: 140, borderRadius: 3, background: GRADIENT }} />
      <div
        style={{
          display: "flex",
          flexDirection: "column",
          justifyContent: "space-between",
        }}
      >
        <span>{format(max)}</span>
        <span>{title}</span>
        <span>{format(min)}</span>
      </div>
    </div>
  );
}
