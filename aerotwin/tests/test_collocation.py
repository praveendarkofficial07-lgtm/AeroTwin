import numpy as np
import pytest

from physics.collocation import (
    boundary_points,
    generate,
    initial_points,
    interior_points,
    save,
)

METHODS = ["random", "sobol"]


@pytest.mark.parametrize("method", METHODS)
def test_counts_and_ranges(method):
    sets = generate(300, 120, 60, method=method, seed=1)
    assert sets["interior"].shape == (300, 4)
    assert sets["boundary"].shape == (120, 4)
    assert sets["initial"].shape == (60, 4)
    for pts in sets.values():
        assert pts.min() >= 0.0 and pts.max() <= 1.0


@pytest.mark.parametrize("method", METHODS)
def test_boundary_points_lie_on_a_face(method):
    pts = boundary_points(120, method=method, seed=2)
    on_face = np.isin(pts[:, :3], [0.0, 1.0]).any(axis=1)
    assert on_face.all()


@pytest.mark.parametrize("method", METHODS)
def test_boundary_uses_all_six_faces(method):
    pts = boundary_points(120, method=method, seed=2)
    faces = {(axis, v) for axis in range(3) for v in (0.0, 1.0) if (pts[:, axis] == v).any()}
    assert len(faces) == 6


@pytest.mark.parametrize("method", METHODS)
def test_initial_points_have_t_zero(method):
    pts = initial_points(60, method=method, seed=3)
    assert np.all(pts[:, 3] == 0.0)


def test_interior_points_are_not_on_the_boundary():
    pts = interior_points(500, seed=4)
    assert not np.isin(pts, [0.0, 1.0]).any()


def test_same_seed_gives_same_points_and_different_seed_differs():
    for method in METHODS:
        a = interior_points(64, method=method, seed=7)
        b = interior_points(64, method=method, seed=7)
        c = interior_points(64, method=method, seed=8)
        assert np.array_equal(a, b)
        assert not np.array_equal(a, c)


def test_unknown_method_raises():
    with pytest.raises(ValueError):
        interior_points(10, method="grid")


def test_save_and_load(tmp_path):
    path = tmp_path / "collocation.npz"
    save(str(path), n_interior=50, n_boundary=20, n_initial=10, method="sobol")
    data = np.load(path)
    assert data["interior"].shape == (50, 4)
    assert data["boundary"].shape == (20, 4)
    assert data["initial"].shape == (10, 4)
