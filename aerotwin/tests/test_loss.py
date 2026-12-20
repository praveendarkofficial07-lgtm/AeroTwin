import torch

from models.pinn import PINN
from physics.heat import exact_solution, sample_boundary, sample_initial, sample_interior
from physics.loss import boundary_loss, initial_loss, pde_loss, total_loss

ALPHA = 0.1
DIM = 3


class ExactModel(torch.nn.Module):
    """The analytic solution wrapped as a model, so the loss should be (almost) zero."""

    def forward(self, x):
        return exact_solution(x, ALPHA)


def make_points():
    torch.manual_seed(0)
    return (
        sample_interior(500, DIM),
        sample_initial(200, DIM),
        sample_boundary(200, DIM),
    )


def test_exact_solution_gives_near_zero_loss():
    pts_f, pts_i, pts_b = make_points()
    total, terms = total_loss(ExactModel(), pts_f, pts_i, pts_b, ALPHA)
    assert total.item() < 1e-8
    for name, value in terms.items():
        assert value.item() < 1e-8, name


def test_random_network_gives_large_loss():
    pts_f, pts_i, pts_b = make_points()
    torch.manual_seed(1)
    model = PINN(in_dim=DIM + 1).to(pts_f.device)
    total, terms = total_loss(model, pts_f, pts_i, pts_b, ALPHA)
    assert total.item() > 1e-2
    assert terms["ic"].item() > 1e-2


def test_wrong_answer_is_penalised_by_every_term():
    pts_f, pts_i, pts_b = make_points()

    class Shifted(ExactModel):
        def forward(self, x):
            return exact_solution(x, ALPHA) + 0.3 + 0.3 * x[:, 3:4]

    model = Shifted()
    assert pde_loss(model, pts_f, ALPHA).item() > 1e-4
    assert initial_loss(model, pts_i).item() > 1e-3
    assert boundary_loss(model, pts_b).item() > 1e-3


def test_weights_scale_the_terms():
    pts_f, pts_i, pts_b = make_points()
    torch.manual_seed(1)
    model = PINN(in_dim=DIM + 1).to(pts_f.device)
    base, terms = total_loss(model, pts_f, pts_i, pts_b, ALPHA, w_pde=1.0, w_ic=10.0, w_bc=10.0)
    doubled, _ = total_loss(model, pts_f, pts_i, pts_b, ALPHA, w_pde=1.0, w_ic=20.0, w_bc=10.0)
    assert abs((doubled - base).item() - 10.0 * terms["ic"].item()) < 1e-5
    only_bc, _ = total_loss(model, pts_f, pts_i, pts_b, ALPHA, w_pde=0.0, w_ic=0.0, w_bc=1.0)
    assert abs(only_bc.item() - terms["bc"].item()) < 1e-6


def test_loss_is_differentiable():
    pts_f, pts_i, pts_b = make_points()
    torch.manual_seed(1)
    model = PINN(in_dim=DIM + 1).to(pts_f.device)
    total, _ = total_loss(model, pts_f, pts_i, pts_b, ALPHA)
    total.backward()
    assert all(p.grad is not None for p in model.parameters())
