import numpy as np
import pytest

from data.sensors import COLUMNS, exact_temperature, load_sensors, split_by_sensor


def test_shapes():
    d = load_sensors()
    assert d["inputs"].shape == (220, 4)
    assert d["noisy"].shape == (220,)
    assert d["truth"].shape == (220,)
    assert d["sensor_id"].shape == (220,)


def test_sensor_and_time_counts():
    d = load_sensors()
    ids, counts = np.unique(d["sensor_id"], return_counts=True)
    assert len(ids) == 20
    assert np.all(counts == 11)
    assert len(np.unique(np.round(d["inputs"][:, 3], 6))) == 11


def test_positions_and_times_in_range():
    d = load_sensors()
    xyz, t = d["inputs"][:, :3], d["inputs"][:, 3]
    assert xyz.min() >= 0.1 and xyz.max() <= 0.9
    assert t.min() > 0 and t.max() <= 1


def test_noise_level():
    d = load_sensors()
    noise = d["noisy"] - d["truth"]
    assert abs(noise.std() - 1e-3) < 3e-4
    assert abs(noise.mean()) < 3e-4


def test_truth_is_close_to_the_analytic_solution():
    d = load_sensors()
    assert np.abs(d["truth"] - exact_temperature(d["inputs"])).max() < 3e-3


def test_split_by_sensor_keeps_sensors_apart():
    d = load_sensors()
    train, test = split_by_sensor(d, n_test=4, seed=0)
    assert len(test["noisy"]) == 44 and len(train["noisy"]) == 176
    assert not set(train["sensor_id"]) & set(test["sensor_id"])


def write_csv(path, header, rows):
    path.write_text(",".join(header) + "\n" + "\n".join(",".join(map(str, r)) for r in rows) + "\n")


def test_rejects_a_file_with_a_missing_column(tmp_path):
    path = tmp_path / "bad.csv"
    write_csv(path, COLUMNS[:-1], [[0.5, 0.5, 0.5, 0.5, 0.1]])
    with pytest.raises(ValueError, match="missing columns"):
        load_sensors(path)


def test_rejects_non_finite_values(tmp_path):
    path = tmp_path / "bad.csv"
    write_csv(path, COLUMNS, [[0.5, 0.5, 0.5, 0.5, 0.1, "nan"]])
    with pytest.raises(ValueError, match="non-finite"):
        load_sensors(path)


def test_rejects_out_of_range_positions(tmp_path):
    path = tmp_path / "bad.csv"
    write_csv(path, COLUMNS, [[1.5, 0.5, 0.5, 0.5, 0.1, 0.1]])
    with pytest.raises(ValueError, match="lie in"):
        load_sensors(path)
