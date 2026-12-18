"""Permit a verified contradiction to revise trust, while protecting other measured successes."""
import torch
from forma.paths import require
from .orthogonal_evidence import Evidence


class Revisable(Evidence):
    def __init__(self):
        super().__init__()
        self.register_buffer("veto",torch.zeros_like(self.votes))

    def forward(self,h):
        x=self.embed(h)
        dissent=(x@self.veto*x).sum(1)
        return super().forward(h)-dissent.square()

    @torch.no_grad()
    def repair(self,h,beneficial):
        # The map is linear in H = phi phi'. Fit a single quadratic correction
        # and discard the dual coefficients. No training records enter inference.
        require(h.shape==(len(beneficial),38) and beneficial.dtype==torch.bool,"invalid constraints")
        before=self.accept(h)
        strength=super().forward(h)
        x=self.embed(h)
        target=torch.where(beneficial,0.,(strength-3.75).clamp_min(0.).sqrt())
        gram=(x@x.mT).square()
        dual=torch.linalg.solve(gram+torch.eye(len(x),dtype=gram.dtype)*1e-10,target)
        candidate=x.mT@(dual[:,None]*x)
        require(torch.isfinite(candidate).all(),"nonfinite correction")
        current=self.veto.clone()
        self.veto.copy_(candidate)
        after=self.accept(h)
        correct_before=before==beneficial
        correct_after=after==beneficial
        lost=int((correct_before&~correct_after).sum())
        gained=int((~correct_before&correct_after).sum())
        admitted=not lost and gained>0
        if not admitted:self.veto.copy_(current)
        return dict(n=len(h),previous=int(correct_before.sum()),beneficial=int(beneficial.sum()),
            corrected=gained,lost=lost,accepted=admitted,final=int((self.accept(h)==beneficial).sum()))
