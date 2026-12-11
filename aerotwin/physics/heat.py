import torch


def heat_residual(model, inputs, alpha):
    """Residual of T_t - alpha * laplacian(T) = 0.
    inputs columns: spatial coords first, time last. Works for 1D, 2D, 3D."""
    inputs = inputs.clone().requires_grad_(True)
    T = model(inputs)
    grad = torch.autograd.grad(T, inputs, torch.ones_like(T), create_graph=True)[0]
    T_t = grad[:, -1:]
    laplacian = 0.0
    for i in range(inputs.shape[1] - 1):
        T_i = grad[:, i : i + 1]
        T_ii = torch.autograd.grad(
            T_i, inputs, torch.ones_like(T_i), create_graph=True
        )[0][:, i : i + 1]
        laplacian = laplacian + T_ii
    return T_t - alpha * laplacian


def exact_solution(inputs, alpha):
    """Unit cube, zero boundary, T0 = prod(sin(pi*x_i)). Used only to validate."""
    pi = torch.pi
    dim = inputs.shape[1] - 1
    spatial = torch.prod(torch.sin(pi * inputs[:, :dim]), dim=1, keepdim=True)
    decay = torch.exp(-dim * alpha * pi**2 * inputs[:, -1:])
    return spatial * decay


def sample_interior(n, dim, device="cpu"):
    """Random collocation points inside the unit cube, t in [0,1]."""
    return torch.rand(n, dim + 1, device=device)


def sample_initial(n, dim, device="cpu"):
    """Random points at t=0 (for the initial condition)."""
    pts = torch.rand(n, dim + 1, device=device)
    pts[:, -1] = 0.0
    return pts


def sample_boundary(n, dim, device="cpu"):
    """Random points on the cube faces (one coordinate fixed aat 0 or 1)."""
    pts = torch.rand(n, dim + 1, device=device)
    axis = torch.randint(0, dim, (n,), device=device)
    side = torch.randint(0, 2, (n,), device=device).float()
    pts[torch.arange(n, device=device), axis] = side
    return pts
