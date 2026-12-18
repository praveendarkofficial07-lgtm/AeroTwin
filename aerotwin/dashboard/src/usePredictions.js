import { useEffect, useState } from "react";

// Expected file format (public/predictions.json):
// {
//   "times": [0, 0.1, ..., 1],          one entry per time step
//   "vertex_count": 4080,               optional, checked when present
//   "values": [[...], [...], ...]       values[timeIndex][vertexIndex], same order as mesh_vertices.json
// }
export function parsePredictions(text) {
  let json;
  try {
    json = JSON.parse(text);
  } catch {
    // The dev server answers a missing file with the index.html page
    if (text.trimStart().startsWith("<")) throw new Error("the file was not found");
    throw new Error("the file is not valid JSON");
  }
  if (!json || !Array.isArray(json.times) || !Array.isArray(json.values)) {
    throw new Error('the file needs "times" and "values" arrays');
  }
  if (json.values.length !== json.times.length) {
    throw new Error(`${json.values.length} value rows for ${json.times.length} times`);
  }
  if (json.times.length === 0) throw new Error("the file has no time steps");
  const vertexCount = json.vertex_count ?? json.values[0].length;
  let min = Infinity;
  let max = -Infinity;
  for (const row of json.values) {
    if (!Array.isArray(row) || row.length !== vertexCount) {
      throw new Error(`every row needs ${vertexCount} values`);
    }
    for (const v of row) {
      if (typeof v !== "number" || Number.isNaN(v)) throw new Error("values must be numbers");
      if (v < min) min = v;
      if (v > max) max = v;
    }
  }
  return { times: json.times, values: json.values, vertexCount, min, max };
}

export default function usePredictions(url = "/predictions.json") {
  const [state, setState] = useState({ status: "loading", data: null, error: null });

  useEffect(() => {
    let cancelled = false;
    fetch(url)
      .then(async (res) => {
        if (!res.ok) throw new Error(`the server answered ${res.status}`);
        return parsePredictions(await res.text());
      })
      .then((data) => {
        if (!cancelled) setState({ status: "ready", data, error: null });
      })
      .catch((err) => {
        if (!cancelled) setState({ status: "error", data: null, error: err.message });
      });
    return () => {
      cancelled = true;
    };
  }, [url]);

  return state;
}
