"""Learn an interface between descriptions, syntax and effects, from the fit partition."""
from __future__ import annotations

import ast
from collections import Counter
import json
import warnings
import sys
import time
import numpy as np
from forma.experience import tasks
from forma.paths import HUMAN,MODELS,STATE,read,sha,key,save,require
from forma.construct import of_source,histogram,train_grounding
from forma.transfer import phrase
from forma.mind import pack

STORAGE=STATE/"grounding"
PATH=MODELS/"effect-words.npz"


def chunk(label):
    return int(key(["practice concepts",label])[:8],16)%4


def make():
    start=time.monotonic()
    available={s["id"]:s for s in tasks()if s["split"]=="fit"}
    archive=HUMAN/"raw/mbpp.jsonl"
    eligible=[]
    words=[]
    counts=[]
    target=[]
    for r in map(json.loads,archive.read_text("utf8").splitlines()):
        s=available.get(r["task_id"])
        if not s:
            continue
        brief=s["prompt"]
        try:
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                y=of_source(r["code"])
            spoken=phrase(brief)
        except (ValueError,SyntaxError,RecursionError):
            continue
        eligible.append(s["id"])
        words.append(spoken)
        counts.append(histogram(brief))
        target.append(y)
    x,z,y=map(np.stack,(words,counts,target))
    ids=np.array(eligible)
    folds=np.array([chunk(available[i]["group"])for i in eligible])
    pack(STORAGE/"input.npz",semantic=x,text=z,targets=y,groups=folds,ids=ids)
    for k in [0,1,2,3,None]:
        use=folds!=k if k is not None else np.ones(len(folds),dtype=bool)
        params=train_grounding(x[use],z[use],y[use])
        f=PATH if k is None else STORAGE/f"outside-{k}.npz"
        pack(f,**params)
        save(f.with_suffix(".json"),dict(count=int(use.sum()),subjects=key(sorted(ids[use].tolist())),
             weight=sha(f),archive=sha(archive),excluded_fold=k,training_source="fit",script=sha(__file__)))
    print("interpretation",x.shape,y.shape,round(time.monotonic()-start,1),flush=True)


if __name__=="__main__":
    make()
