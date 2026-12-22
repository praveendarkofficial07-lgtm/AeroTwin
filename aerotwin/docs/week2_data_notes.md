# Week 2 data notes

## Source
`data/sensors.csv` is **synthetic**, not measured. `data/make_sensors.py` solves the 3D heat equation with the
finite difference solver (`data/fd_solver.py`, 33 x 33 x 33 grid, alpha = 0.1, zero temperature on the faces,
initial temperature sin(pi x) sin(pi y) sin(pi z)), reads the solution at fixed sensor positions by
interpolation, and adds Gaussian noise.

## Contents
- Columns: `x, y, z, t, T_true, T_noisy`. 220 readings, no missing values.
- 20 sensors with 11 readings each. Sensor positions lie between 0.11 and 0.88
  on every axis, so none is on a face (where T is 0).
- 11 reading times: 0.100, 0.199, 0.299, 0.398, 0.498, 0.597, 0.697, 0.796, 0.896, 0.996, 1.000. They are not exactly 0.1 apart, because they are solver steps.
- True temperature runs from 0.0087 to 0.4987; noisy readings from 0.0073 to 0.4985
  (0 noisy readings are below zero).

## Noise
- Noise = `T_noisy - T_true`: mean -6.0e-05, standard deviation 9.62e-04 (set to 1e-3).
- Signal-to-noise ratio (mean true temperature divided by the noise standard deviation): about 336 at the first time
  and about 23 at the last. The late readings are the noisiest in relative terms.

## Things to know before Week 3
- `T_true` comes from the solver and the interpolation between grid points, so it differs from the analytic solution by up to
  1.7e-03. That is larger than the noise (9.6e-04), so even a perfect model of the analytic solution
  will still miss some readings by about that much.
- Week 3 must recover alpha = 0.1 from `T_noisy` alone. `T_true` and the analytic solution are for checking, not for training.
- The earlier EDA notebook (`notebooks/eda_sensors.ipynb`) fitted a line to ln(T) at each sensor and got alpha close to 0.1, which
  shows the readings carry enough information to recover it.

## Loader
`from data.sensors import load_sensors, split_by_sensor`

- `load_sensors()` returns `inputs` (n, 4: x, y, z, t), `noisy`, `truth` and `sensor_id`, and raises `ValueError` for missing
  columns, missing values, or positions and times outside [0, 1].
- `split_by_sensor(data, n_test=4, seed=0)` holds out whole sensors for validation.
- Tests: `tests/test_sensors.py`.
