import numpy as np
from ml.mesh_io import load_and_normalize_mesh


def test_obj_normalizes_to_unit_cube(tmp_path):
    obj = tmp_path / "sample.obj"
    obj.write_text("v -10 0 2\nv 10 5 2\nv 0 20 12\n")
    normed, meta = load_and_normalize_mesh(str(obj))
    assert normed.shape == (3, 3)
    assert meta["count"] == 3
    assert np.all(normed >= 0.0) and np.all(normed <= 1.0)


def test_stl_normalizes_to_unit_cube(tmp_path):
    stl = tmp_path / "sample.stl"
    stl.write_text(
        "solid blade\n"
        "facet normal 0 0 1\nouter loop\n"
        "vertex 0 0 0\nvertex 2 0 0\nvertex 0 4 0\n"
        "endloop\nendfacet\nendsolid blade\n"
    )
    normed, meta = load_and_normalize_mesh(str(stl))
    assert normed.shape == (3, 3)
    assert meta["count"] == 3
    assert np.all(normed >= 0.0) and np.all(normed <= 1.0)
