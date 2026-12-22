"""Load the cleaned sensor readings for the Week 3 inverse problem.

data/sensors.csv has one row per reading: the sensor position (x, y, z), the time t, the true
temperature from the finite difference solver (T_true) and the noisy reading a real sensor
would give (T_noisy).

Run from the project folder to check the file and write docs/week2_data_notes.md:
  python -m data.sensors
"""

import csv

import numpy as np

SENSORS_PATH = "data/sensors.csv"
NOTES_PATH = "docs/week2_data_notes.md"
COLUMNS = ["x", "y", "z", "t", "T_true", "T_noisy"]
ALPHA = 0.1  # the diffusivity used to generate the data; Week 3 must recover it


def load_sensors(path=SENSORS_PATH):
    """Returns a dict of arrays:
    inputs     (n, 4)  columns x, y, z, t, ready to feed to the network
    noisy      (n,)    noisy temperature readings (the data to fit)
    truth      (n,)    true temperatures from the solver (for checking only)
    sensor_id  (n,)    integer id of the sensor each reading came from
    """
    with open(path, newline="") as f:
        reader = csv.DictReader(f)
        missing = [c for c in COLUMNS if c not in (reader.fieldnames or [])]
        if missing:
            raise ValueError(f"{path} is missing columns: {missing}")
        rows = [[float(row[c]) for c in COLUMNS] for row in reader]
    data = np.array(rows)
    if data.size == 0:
        raise ValueError(f"{path} has no readings")
    if not np.isfinite(data).all():
        raise ValueError(f"{path} contains missing or non-finite values")
    inputs = data[:, :4]
    if inputs.min() < 0 or inputs.max() > 1:
        raise ValueError("positions and times must lie in [0, 1]")
    _, sensor_id = np.unique(np.round(inputs[:, :3], 9), axis=0, return_inverse=True)
    return {
        "inputs": inputs,
        "noisy": data[:, 5],
        "truth": data[:, 4],
        "sensor_id": sensor_id.ravel(),
    }


def split_by_sensor(data, n_test=4, seed=0):
    """Hold out whole sensors for validation. Returns (train, test) dicts of arrays."""
    ids = np.unique(data["sensor_id"])
    test_ids = np.random.default_rng(seed).choice(ids, size=n_test, replace=False)
    mask = np.isin(data["sensor_id"], test_ids)
    return {k: v[~mask] for k, v in data.items()}, {k: v[mask] for k, v in data.items()}


def exact_temperature(inputs, alpha=ALPHA):
    """The analytic solution, for checking only (the PINN in Week 3 must not use it)."""
    x, y, z, t = inputs.T
    return np.sin(np.pi * x) * np.sin(np.pi * y) * np.sin(np.pi * z) * np.exp(-3 * alpha * np.pi**2 * t)


def describe(data):
    inputs, noisy, truth = data["inputs"], data["noisy"], data["truth"]
    noise = noisy - truth
    times = np.unique(np.round(inputs[:, 3], 6))
    first = np.isclose(inputs[:, 3], times[0])
    last = np.isclose(inputs[:, 3], times[-1])
    n_sensors = len(np.unique(data["sensor_id"]))
    return {
        "n": len(noisy),
        "n_sensors": n_sensors,
        "per_sensor": len(noisy) // n_sensors,
        "times": times,
        "pos_min": inputs[:, :3].min(),
        "pos_max": inputs[:, :3].max(),
        "truth_min": truth.min(),
        "truth_max": truth.max(),
        "noisy_min": noisy.min(),
        "noisy_max": noisy.max(),
        "n_negative": int((noisy < 0).sum()),
        "noise_mean": noise.mean(),
        "noise_std": noise.std(),
        "snr_first": truth[first].mean() / noise.std(),
        "snr_last": truth[last].mean() / noise.std(),
        "interp_err": np.abs(truth - exact_temperature(inputs)).max(),
    }


def build_notes(d):
    times = ", ".join(f"{t:.3f}" for t in d["times"])
    return f"""# Week 2 data notes

## Source
`data/sensors.csv` is **synthetic**, not measured. `data/make_sensors.py` solves the 3D heat equation with the
finite difference solver (`data/fd_solver.py`, 33 x 33 x 33 grid, alpha = {ALPHA}, zero temperature on the faces,
initial temperature sin(pi x) sin(pi y) sin(pi z)), reads the solution at fixed sensor positions by
interpolation, and adds Gaussian noise.

## Contents
- Columns: `x, y, z, t, T_true, T_noisy`. {d['n']} readings, no missing values.
- {d['n_sensors']} sensors with {d['per_sensor']} readings each. Sensor positions lie between {d['pos_min']:.2f} and {d['pos_max']:.2f}
  on every axis, so none is on a face (where T is 0).
- {len(d['times'])} reading times: {times}. They are not exactly 0.1 apart, because they are solver steps.
- True temperature runs from {d['truth_min']:.4f} to {d['truth_max']:.4f}; noisy readings from {d['noisy_min']:.4f} to {d['noisy_max']:.4f}
  ({d['n_negative']} noisy readings are below zero).

## Noise
- Noise = `T_noisy - T_true`: mean {d['noise_mean']:.1e}, standard deviation {d['noise_std']:.2e} (set to 1e-3).
- Signal-to-noise ratio (mean true temperature divided by the noise standard deviation): about {d['snr_first']:.0f} at the first time
  and about {d['snr_last']:.0f} at the last. The late readings are the noisiest in relative terms.

## Things to know before Week 3
- `T_true` comes from the solver and the interpolation between grid points, so it differs from the analytic solution by up to
  {d['interp_err']:.1e}. That is larger than the noise ({d['noise_std']:.1e}), so even a perfect model of the analytic solution
  will still miss some readings by about that much.
- Week 3 must recover alpha = {ALPHA} from `T_noisy` alone. `T_true` and the analytic solution are for checking, not for training.
- The earlier EDA notebook (`notebooks/eda_sensors.ipynb`) fitted a line to ln(T) at each sensor and got alpha close to {ALPHA}, which
  shows the readings carry enough information to recover it.

## Loader
`from data.sensors import load_sensors, split_by_sensor`

- `load_sensors()` returns `inputs` (n, 4: x, y, z, t), `noisy`, `truth` and `sensor_id`, and raises `ValueError` for missing
  columns, missing values, or positions and times outside [0, 1].
- `split_by_sensor(data, n_test=4, seed=0)` holds out whole sensors for validation.
- Tests: `tests/test_sensors.py`.
"""


def main():
    data = load_sensors()
    info = describe(data)
    notes = build_notes(info)
    with open(NOTES_PATH, "w") as f:
        f.write(notes)
    print(f"loaded {info['n']} readings from {info['n_sensors']} sensors")
    print(f"inputs {data['inputs'].shape}, noisy {data['noisy'].shape}, truth {data['truth'].shape}")
    print(f"noise std {info['noise_std']:.2e}, solver vs analytic max {info['interp_err']:.2e}")
    print(f"saved {NOTES_PATH}")


if __name__ == "__main__":
    main()
