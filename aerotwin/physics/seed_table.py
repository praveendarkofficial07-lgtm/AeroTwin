"""Summarise the runs in outputs/pinn_runs.csv into docs/pinn_results.md (mean and spread over seeds).

Each run of `python -m physics.train_pinn --seed S` appends one row to outputs/pinn_runs.csv.
This keeps the latest run for every seed trained with the default weights (1 / 10 / 10).

Run from the project folder:  python -m physics.seed_table
"""

import csv
import re
import statistics

RUNS_PATH = "outputs/pinn_runs.csv"
OUT_PATH = "docs/pinn_results.md"
DEEPXDE_RESULTS = "docs/pinn_deepxde_results.txt"
WEIGHTS = (1.0, 10.0, 10.0)
METRICS = [
    ("rel_l2", "Relative L2 error", "{:.2%}"),
    ("mean_abs", "Mean abs error", "{:.2e}"),
    ("mean_res", "Mean abs residual", "{:.2e}"),
    ("max_res", "Max abs residual", "{:.2e}"),
    ("seconds", "Training time (s)", "{:.0f}"),
]


def read_runs(path=RUNS_PATH):
    with open(path, newline="") as f:
        return [{k: float(v) for k, v in row.items()} for row in csv.DictReader(f)]


def weights_of(row):
    return (row["w_pde"], row["w_ic"], row["w_bc"])


def latest_by_seed(rows, weights=WEIGHTS):
    """The last run for each seed that used the given loss weights."""
    out = {}
    for row in rows:
        if weights_of(row) == weights:
            out[int(row["seed"])] = row
    return dict(sorted(out.items()))


def spread(values):
    return {
        "mean": statistics.mean(values),
        "std": statistics.stdev(values) if len(values) > 1 else 0.0,
        "min": min(values),
        "max": max(values),
    }


def read_deepxde(path=DEEPXDE_RESULTS):
    try:
        text = open(path).read()

        def grab(key):
            return float(re.search(key + r"\s*:\s*([0-9.eE+-]+)", text).group(1))

        return {
            "rel_l2": grab("relative L2 error") / 100,
            "mean_abs": grab("mean abs error"),
            "mean_res": grab(r"mean \|residual\|"),
            "max_res": grab(r"max \|residual\|"),
        }
    except Exception:
        return None


def build_report(by_seed, equal_weights_rows, deepxde):
    seeds = list(by_seed)
    stats = {key: spread([by_seed[s][key] for s in seeds]) for key, _, _ in METRICS}
    lines = [
        "# PINN results over three seeds",
        "",
        "Model: 4 x 50 tanh network trained by `physics/train_pinn.py` with the loss in `physics/loss.py`: 5000 Adam iterations,",
        "learning rate 1e-3, loss weights 1 (PDE) / 10 (initial) / 10 (boundary), on the same 4000 / 500 / 1000 collocation points.",
        "Because the collocation points are fixed, the seed changes only the network's initial weights.",
        "Errors are measured against the exact solution on 20,000 fresh random points.",
        "",
        "## Per seed",
        "",
        "| Seed | " + " | ".join(label for _, label, _ in METRICS) + " |",
        "|---|" + "---|" * len(METRICS),
    ]
    for s in seeds:
        lines.append(f"| {s} | " + " | ".join(fmt.format(by_seed[s][key]) for key, _, fmt in METRICS) + " |")
    for name in ("mean", "std", "min", "max"):
        label = {"mean": "**Mean**", "std": "Std (sample)", "min": "Min", "max": "Max"}[name]
        lines.append(f"| {label} | " + " | ".join(fmt.format(stats[key][name]) for key, _, fmt in METRICS) + " |")
    lines += ["", f"Seeds used: {', '.join(str(s) for s in seeds)} ({len(seeds)} runs).", ""]

    rel = stats["rel_l2"]
    lines += ["## What it shows", ""]
    lines.append(
        f"- The relative L2 error is {rel['mean']:.2%} on average, with a range of {rel['min']:.2%} to {rel['max']:.2%} "
        f"across seeds (std {rel['std']:.2%})."
    )
    res = stats["mean_res"]
    lines.append(
        f"- The mean residual averages {res['mean']:.2e} (range {res['min']:.2e} to {res['max']:.2e})."
    )
    if deepxde:
        inside = rel["min"] <= deepxde["rel_l2"] <= rel["max"]
        verdict = (
            "so the difference in accuracy is not clearly real."
            if inside
            else "so DeepXDE may be slightly more accurate here (it is only one run)."
        )
        lines.append(
            f"- DeepXDE's single run ({deepxde['rel_l2']:.2%}) is {'inside' if inside else 'outside'} this range, {verdict}"
        )
        lines.append(
            f"- The average mean residual here is {res['mean'] / deepxde['mean_res']:.1f} times DeepXDE's "
            f"({deepxde['mean_res']:.2e})."
        )
    lines.append(
        "- Differences between variants that are smaller than the seed-to-seed range above should not be read as real."
    )
    if equal_weights_rows:
        row = equal_weights_rows[-1]
        lines += [
            "",
            "## Loss weights (one run)",
            "",
            f"Seed {int(row['seed'])} with the initial and boundary weights set to 1: relative L2 error {row['rel_l2']:.2%}, "
            f"mean residual {row['mean_res']:.2e}, max residual {row['max_res']:.2e}.",
            (
                "The mean residual is lower than in every seed with weights 1 / 10 / 10, so the change is larger than the seed spread."
                if row["mean_res"] < res["min"]
                else "The mean residual is within the range of the seeds with weights 1 / 10 / 10, so the weights made no clear difference."
            ),
        ]
    lines += [
        "",
        "## Limitations",
        "",
        "Three seeds is a small sample, so the standard deviation is a rough guide. The collocation points were not changed between seeds.",
        "",
    ]
    return "\n".join(lines)


def main():
    rows = read_runs()
    by_seed = latest_by_seed(rows)
    if len(by_seed) < 3:
        raise SystemExit(f"need 3 seeds with weights {WEIGHTS}, found {sorted(by_seed)}; run train_pinn with the missing seeds")
    equal = [r for r in rows if weights_of(r) == (1.0, 1.0, 1.0)]
    text = build_report(by_seed, equal, read_deepxde())
    with open(OUT_PATH, "w") as f:
        f.write(text)
    print(text)
    print(f"saved {OUT_PATH}")


if __name__ == "__main__":
    main()
