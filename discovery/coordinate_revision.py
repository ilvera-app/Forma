"""Revision with a learned one-sided veto on previously promoted changes."""
import torch
from forma.paths import require
from .orthogonal_evidence import Evidence


class RevisingEvidence(Evidence):
    def __init__(self):
        super().__init__()
        self.register_buffer("center", torch.zeros(76, dtype=torch.float64))
        self.register_buffer("scale", torch.ones_like(self.center))
        self.register_buffer("veto", torch.zeros(77, 77, dtype=torch.float64))

    def features(self, h):
        z = (self.embed(h) - self.center) / self.scale
        return torch.cat([z, torch.full_like(z[:, :1], 2.**.5)], 1)

    def forward(self, h):
        z = self.features(h)
        correction = (z @ self.veto * z).sum(1).relu()
        return super().forward(h) - correction.square()

    @torch.no_grad()
    def revise(self, h, beneficial):
        """Train a quadratic decision boundary, keeping the previous successful signs."""
        require(h.shape == (len(beneficial), 38) and beneficial.dtype == torch.bool,
                "invalid correction batch")
        before = self.accept(h)
        lost = gains = 0
        admit = False
        if (before & ~beneficial).any():
            prior = (self.center.clone(), self.scale.clone(), self.veto.clone())
            x = self.embed(h)
            self.center.copy_(x.mean(0))
            self.scale.copy_(x.std(0, unbiased=False).clamp_min(.002))
            z = self.features(h)
            # Each update is an orthogonal projection of the veto weights onto
            # one constraint. Use a Gram matrix for training only.
            gram = (z @ z.mT).square()
            coefficient = torch.zeros(len(z), dtype=torch.float64)
            sign = 1. - 2. * beneficial.double()
            required = torch.where(beneficial, .05, (super().forward(h) - 3.).clamp_min(.1).sqrt())
            for _ in range(500):
                gap = required - sign * (gram @ coefficient)
                wrong = (gap > 1e-8).nonzero().flatten()
                if not len(wrong):
                    break
                for j in wrong:
                    step = (required[j] - sign[j] * (coefficient @ gram[j])).clamp_min(0.)
                    coefficient[j] += sign[j] * step / gram[j, j]
            self.veto.copy_(z.mT @ (coefficient[:, None] * z))
            after = self.accept(h)
            ok = before == beneficial
            lost = int((ok & (after != beneficial)).sum())
            gains = int((~ok & (after == beneficial)).sum())
            admit = not lost and gains > 0 and bool(self.veto.isfinite().all())
            if not admit:
                self.center.copy_(prior[0])
                self.scale.copy_(prior[1])
                self.veto.copy_(prior[2])
        return dict(n=len(h), previous=int((before == beneficial).sum()), gained=gains, lost=lost,
                    admitted=admit, final=int((self.accept(h) == beneficial).sum()),
                    wrong_promotions=int((self.accept(h) & ~beneficial).sum()))
