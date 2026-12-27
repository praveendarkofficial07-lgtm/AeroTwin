import os
import numpy as np
import pytest

from data.make_inverse_data import ALPHAS, NOISE_PERCENTS, OUT_DIR


@pytest.mark.parametrize("alpha", ALPHAS)
@pytest.mark.parametrize("noise_pct", NOISE_PERCENTS)
def test_inverse_dataset_loads_and_matches_noise(alpha, noise_pct):
    a_tag = str(alpha).replace(".", "p")
    path = os.path.join(OUT_DIR, f"inverse_alpha{a_tag}_noise{noise_pct}.npz")
    assert os.path.exists(path), f"Missing {path}"

    d = np.load(path)
    assert "pts" in d and "temps" in d and "true_alpha" in d
    assert np.isclose(float(d["true_alpha"]), alpha)
    assert d["pts"].shape == (220, 4)
    assert d["temps"].shape == (220,)

    diff_std = float(np.std(d["temps"] - d["temps_clean"]))
    target_std = float(d["noise_std_target"])
    if noise_pct == 0:
        assert diff_std == 0.0
    else:
        # 220 samples: allow sampling variance around target std
        assert abs(diff_std - target_std) / target_std < 0.25
