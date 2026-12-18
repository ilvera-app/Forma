"""Compare a learned score with the same model fitted after thinning alternatives."""
from __future__ import annotations

import sys
import time
from .distribution_fit import practice,R,WORK,locations
from .induction import FOLDS,SEEDS
from forma import distribution,learn
from forma.paths import read,key,digest,require,sha,seal,save,canonical,HOME,MODELS,atomic

WEIGHTS=WORK/"parameters"
PARAMS=R/"parameters"
MODELS_OF_CHOICE=("full-0","full-1","full-2","thin-0","thin-1","thin-2","nonlinear")


def train(mode):
    require(mode in ("thin","full","nonlinear"),"Practice method")
    names=[mode]if mode=="nonlinear"else [mode+"-"+str(i)for i in range(3)]
    for name in names:
        require(not (WEIGHTS/(name+".npz")).exists() and not (PARAMS/(name+".json")).exists(),
                "Preserve the previous weights and their receipt")
    examples=practice(mode=="thin")
    provenance=dict(data=[sha(locations(i)[1])for i in range(FOLDS)],
        features=sha(distribution.__file__),neural=sha(learn.__file__),script=sha(__file__))
    if mode=="nonlinear":
        # Same seed, update count, optimizer, loss, batch cardinality and events as sampled training.
        learner,stats=learn.fit(examples,seed=SEEDS[0],steps=920,batch=22,log=lambda d:print(d,flush=True))
        file=WEIGHTS/(mode+".npz")
        learner.save(file)
        seal(PARAMS/(mode+".json"),dict(stats=stats,model=sha(file),origin=provenance))
        print(mode,stats["last_loss"],flush=True)
    else:
        for index,(model,stats)in enumerate(distribution.conditioned(examples)):
            stem=mode+"-"+str(index)
            file=WEIGHTS/(stem+".npz")
            model.save(file)
            seal(PARAMS/(stem+".json"),dict(stats=stats,model=sha(file),origin=provenance))
            print(stem,stats,flush=True)


if __name__=="__main__":train(sys.argv[1])
