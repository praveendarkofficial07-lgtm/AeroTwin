import pytest
import torch

from ml.inverse import InverseHeatPINN, make_clean_synthetic_sensors, train_inverse


def test_alpha_stays_positive():
    model = InverseHeatPINN(init_alpha=0.05)
    assert model.alpha.item() > 0
    with torch.no_grad():
        model.log_alpha.fill_(-100.0)
    assert model.alpha.item() >= 0.0
    with pytest.raises(ValueError):
        InverseHeatPINN(init_alpha=-0.01)


@pytest.mark.parametrize("init_alpha", [0.02, 0.2])
def test_recovers_alpha_clean_data(init_alpha):
    true_alpha = 0.05
    pts, temps = make_clean_synthetic_sensors(true_alpha=true_alpha, n_sensors=20, n_times=11)
    model, history = train_inverse(
        pts,
        temps,
        init_alpha=init_alpha,
        steps=4000,
        lr_net=1e-3,
        lr_alpha=3e-3,
        w_pde=5.0,
        w_data=50.0,
        log_every=1000,
    )
    recovered = model.alpha.item()
    rel_err = abs(recovered - true_alpha) / true_alpha
    assert len(history) >= 2
    assert rel_err < 0.05, f"init={init_alpha}: recovered {recovered:.5f}, rel_err={rel_err:.2%}"
