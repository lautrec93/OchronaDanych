"""Architektura sieci do zadania 1. Nie zmieniaj: wagi w model.pt pasuja tylko do niej.

Wejscie: tensor (N, 1, 28, 28), piksele w zakresie [0, 1]. Wyjscie: logity (N, 10).
Wczytanie: model = Siec(); model.load_state_dict(torch.load("model.pt", weights_only=True)); model.eval()
"""
import torch.nn as nn
import torch.nn.functional as F


class Siec(nn.Module):
    def __init__(self):
        super().__init__()
        self.conv1 = nn.Conv2d(1, 16, 5)
        self.conv2 = nn.Conv2d(16, 32, 5)
        self.fc = nn.Linear(32 * 4 * 4, 10)

    def forward(self, x):
        x = F.max_pool2d(F.relu(self.conv1(x)), 2)
        x = F.max_pool2d(F.relu(self.conv2(x)), 2)
        return self.fc(x.flatten(1))
