"""Slowly integrate the fast learner in weight space. Replay and optimizer survive vetoes."""
from .rehearsed_tensor import Rehearsed,torch,copy

class Steady(Rehearsed):
    def update(self,batches):
        if not self.log:return super().update(batches)
        before=copy.deepcopy(self.teacher)
        r=super().update(batches)
        prior,old=self.state_of(before)
        with torch.no_grad():
            candidate=copy.deepcopy(before)
            for dst,src in zip(candidate.parameters(),self.student.parameters(),strict=True):
                dst.lerp_(src,.125)
        current,new=self.state_of(candidate)
        loss=int((prior&~current).sum())
        accept=not loss and new<old
        self.teacher=candidate if accept else before
        r.update(student_accepted=r["accepted"],student_loss=r["new"],accepted=accept,
                  lost=loss,new=new,proposed=int(current.sum()))
        return r
