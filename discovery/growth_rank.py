"""Learn relative causal effects inside each program while retaining absolute predictions."""
from .delta_memory import Protected,np
from .consequence_space import UTILITY

class Relative(Protected):
    def observe(self,x,y):
        # Conditional centering eliminates a task-specific offset. Compute the
        # implicit sum of all pairwise outer products without building pairs.
        if len(x)==0:return
        super().observe(x,y)
        centered=x-x.mean(0)
        effect=y-y.mean(0)
        self.A+=centered.T@centered
        self.b+=centered.T@effect
        good=y[:,2]>0
        if good.any()and not good.all():
            positive=x[good].mean(0)
            target=y[good].mean(0)
            differences=positive-x[~good]
            changes=target-y[~good]
            # One task contributes comparable mass regardless of catalogue length.
            w=8/len(changes)
            self.A+=w*(differences.T@differences)
            self.b+=w*(differences.T@changes)
