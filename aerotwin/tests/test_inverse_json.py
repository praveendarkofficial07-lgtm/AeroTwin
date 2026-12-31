import json
import os


def test_inverse_result_json_schema_and_accuracy():
    path = "dashboard/public/inverse_result.json"
    assert os.path.exists(path), f"Missing {path}"

    with open(path) as f:
        data = json.load(f)

    for key in ("alpha_true", "alpha_final", "init_alpha", "history"):
        assert key in data, f"Missing key: {key}"

    true_a = float(data["alpha_true"])
    final_a = float(data["alpha_final"])
    assert true_a > 0 and final_a > 0
    assert abs(final_a - true_a) / true_a < 0.05

    history = data["history"]
    assert isinstance(history, list) and len(history) >= 2
    for step, alpha_val in history:
        assert step >= 0
        assert alpha_val > 0
