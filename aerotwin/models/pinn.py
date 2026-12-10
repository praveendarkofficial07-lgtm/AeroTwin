from torch import nn


class PINN(nn.Module):
    def __init__(self, in_dim, hidden=64, layers=4):
        super().__init__()
        mods = [nn.Linear(in_dim, hidden), nn.Tanh()]
        for _ in range(layers - 1):
            mods += [nn.Linear(hidden, hidden), nn.Tanh()]
        mods.append(nn.Linear(hidden, 1))
        self.net = nn.Sequential(*mods)

    def forward(self, x):
        return self.net(x)
