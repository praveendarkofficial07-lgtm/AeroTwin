"""Mesh ingestion utility: load ASCII OBJ or STL vertices and scale into [0, 1]^3."""

import numpy as np


def load_obj_vertices(path: str) -> np.ndarray:
    verts = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            if line.startswith("v "):
                parts = line.strip().split()
                verts.append([float(parts[1]), float(parts[2]), float(parts[3])])
    if not verts:
        raise ValueError(f"No vertices found in {path}")
    return np.asarray(verts, dtype=np.float32)


def load_stl_vertices(path: str) -> np.ndarray:
    verts = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            s = line.strip()
            if s.startswith("vertex "):
                parts = s.split()
                verts.append([float(parts[1]), float(parts[2]), float(parts[3])])
    if not verts:
        raise ValueError(f"No vertices found in {path}")
    return np.asarray(verts, dtype=np.float32)


def normalize_to_unit_cube(vertices: np.ndarray) -> tuple[np.ndarray, dict]:
    v = np.asarray(vertices, dtype=np.float32)
    vmin = v.min(axis=0)
    vmax = v.max(axis=0)
    span = np.maximum(vmax - vmin, 1e-8)
    scale = float(span.max())
    normed = (v - vmin) / scale
    meta = {
        "min": vmin.tolist(),
        "max": vmax.tolist(),
        "scale": scale,
        "count": int(v.shape[0]),
    }
    return normed, meta


def load_and_normalize_mesh(path: str) -> tuple[np.ndarray, dict]:
    low = path.lower()
    if low.endswith(".obj"):
        verts = load_obj_vertices(path)
    elif low.endswith(".stl"):
        verts = load_stl_vertices(path)
    else:
        raise ValueError(f"Unsupported mesh format: {path}")
    return normalize_to_unit_cube(verts)
