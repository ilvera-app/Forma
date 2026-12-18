"""Permit new features to reshape their predecessors in the training copy."""
import torch
from .online_basis import BasisStream


class AdaptiveBasis(BasisStream):
    def _optimizer(self):
        return torch.optim.AdamW(self.net.parameters(), lr=.003)

    def _expand(self):
        # Extend the existing optimizer as well as the net. This preserves
        # estimates of gradient moments, including after a checkpoint restart.
        with torch.random.fork_rng(devices=[]):
            torch.manual_seed(self.settings["seed"] + 991*len(self.net.layers))
            self.net.extend()
            tail = self.net.layers[-1].readout[-1]
            torch.nn.init.zeros_(tail.weight)
            torch.nn.init.zeros_(tail.bias)
        self.optimizer.add_param_group(dict(params=list(self.net.layers[-1].parameters())))
        self.born.append(self.step)
        self.age = 0

    def _record(self, loss):
        self.settings["grow"] = self._enabled
        return super()._record(loss)

    def update(self, x, z):
        self._enabled = self.settings["grow"]
        try:
            # Train through all earlier features. Restore the capacity rule
            # at measurement time after each gradient update.
            self.settings["grow"] = False
            return super().update(x,z)
        finally:
            self.settings["grow"] = self._enabled
