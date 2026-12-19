import numpy as np

from data.generate_hotwall import solve_hotwall


def test_maximum_principle():
    _, _, T = solve_hotwall(n=17)
    assert T.min() >= -1e-12
    assert T.max() <= 1 + 1e-12


def test_boundary_values_hold_at_every_time():
    _, _, T = solve_hotwall(n=17)
    assert np.all(T[:, 0, :, :] == 1.0)  # hot wall at x = 0
    assert np.all(T[:, -1, :, :] == 0.0)  # cold face at x = 1
    assert np.all(T[:, 1:, 0, :] == 0.0)  # cold faces y = 0 and y = 1 (hot wall wins on shared edges)
    assert np.all(T[:, 1:, -1, :] == 0.0)
    assert np.all(T[:, 1:, :, 0] == 0.0)  # cold faces z = 0 and z = 1
    assert np.all(T[:, 1:, :, -1] == 0.0)


def test_heat_flows_in_from_the_hot_wall():
    _, _, T = solve_hotwall(n=17)
    mean = T[:, 1:-1, 1:-1, 1:-1].mean(axis=(1, 2, 3))
    assert np.all(np.diff(mean) > 0)  # the inside keeps warming
    mid = T.shape[1] // 2
    line = T[-1, :, mid, mid]
    assert np.all(np.diff(line) <= 1e-12)  # cooler the farther from the hot wall


def test_times_and_shape():
    _, times, T = solve_hotwall(n=17)
    assert T.shape == (11, 17, 17, 17)
    assert np.allclose(times, np.linspace(0, 1, 11))
