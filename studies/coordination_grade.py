"""After archive lock, task generation failed on device 65. Keep all models and devices.
Retry the same task generator on subsequent disjoint seeds until four goals are feasible.
No student predictions or scores are used to pick starts.
"""
from . import coordination as study
from .coupling_owner import challenges
from forma.paths import seal,sha

def feasible(seed,m):
    for j in range(100000):
        try:
            tasks=challenges(seed+j*1000,m)
        except ValueError as e:
            if str(e)!="No nontrivial goal":raise
            continue
        if j:seal(study.OUT/f"retry{seed}.json",dict(script=sha(__file__),seed=seed,skips=j))
        return tasks
    raise ValueError("No feasible batch")

if __name__=="__main__":
    study.challenges=feasible
    study.report()
