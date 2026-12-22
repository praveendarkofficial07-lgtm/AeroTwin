# Clean clone dry run

Run on 2026-12-22 18:35 with `bash dry_run.sh Praveen`.
It clones branch `Praveen` (commit `6047df5`) into a temporary folder, builds a fresh Python environment from
`requirements.txt` and runs every step below from scratch. Python: Python 3.12.16; PyTorch: 2.16.0; Node: v26.5.0.

| Step | Result | Seconds |
|---|---|---|
| Clone branch Praveen | PASS | 7 |
| Create a fresh Python environment | PASS | 2 |
| Install requirements.txt | PASS | 96 |
| Run the test suite | PASS | 34 |
| Train the PINN (seed 0) | PASS | 41 |
| Compare with the finite difference solver | PASS | 2 |
| Physics audit (also trains the box model) | PASS | 39 |
| Export predictions | PASS | 1 |
| Check predictions.json | PASS | 0 |
| Sensor loader and hot wall reference | PASS | 0 |
| Dashboard install and build | PASS | 10 |

Every step passed from a clean clone.
