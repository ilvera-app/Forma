"""Build the common encoder and matched controls. Fit split only."""
from __future__ import annotations

import time
import sys
import numpy as np
from .experience import SAMPLES
from .paths import MODELS, require, key, read, sha, save
from .learn import load_lessons,fit
from .mind import KINDS,Mind

FAMILIES=("locate","behavior","investigate","code","visual","writing","arena")
# 7 * 320 updates for all questions and exactly the same total steps for separates.
STEPS=2240
SEED=18403


def corpus(split):
    require(split in ("fit","development"),"Evaluation is separate")
    samples=[]
    receipts={}
    for family in FAMILIES:
        f=SAMPLES/f"{split}-{family}.npz"
        m=read(f.with_suffix(".json"))
        require(m["family"]==family and m["split"]==split and m["sha256"]==sha(f),
                f"Changed {family} experience")
        part=load_lessons(f)
        require(len(part)==sum(m["families"].values()) and sum(r.size for r in part)==m["rows"],
                "Missing observations")
        receipts[family]=key(m)
        samples.extend(part)
    require(set(s.kind for s in samples)==set(KINDS),"Missing question families")
    return samples,receipts


def train(samples,materials,label,steps=STEPS,seed=SEED,variant="shared"):
    start=time.monotonic()
    log=[]
    def record(d):
        log.append(d)
        print(label,d,flush=True)
    model,stats=fit(samples,steps=steps,seed=seed,architecture=variant,log=record)
    out=MODELS/f"{label}.npz"
    model.save(out)
    stats.update(label=label,materials=materials,history=log,seconds=round(time.monotonic()-start,3),
                 sha256=sha(out),source="fit")
    save(out.with_suffix(".json"),stats)
    print(label,stats["sha256"][:12],stats["seconds"],flush=True)


def build(mode="common"):
    data,materials=corpus("fit")
    if mode=="common":
        train(data,materials,"common")
    elif mode=="local":
        train(data,materials,"local",variant="local")
    elif mode=="separate":
        for k in KINDS:
            train([s for s in data if s.kind==k],materials,"single-"+k,steps=STEPS//len(KINDS))
    elif mode.startswith("seed-") and mode[5:].isdecimal():
        train(data,materials,mode,seed=int(mode[5:]))
    else:
        raise ValueError(mode)


class Comparison:
    def __init__(self,mode):
        require(mode in ("local","separate"),"Unknown comparison")
        self.models={k:Mind(MODELS/f"single-{k}.npz")for k in KINDS} if mode=="separate" else {}
        self.common=Mind(MODELS/"local.npz") if mode=="local"else None
        self.identity=key([v.identity for v in self.models.values()])if self.models else self.common.identity
        self.mode=mode

    @property
    def total_rows(self):
        return sum(m.total_rows for m in self.models.values())if self.models else self.common.total_rows

    def read(self,kind,observations,*,no_context=False):
        if self.common:
            return self.common.read(kind,observations,no_context=True)
        return self.models[kind].read(kind,observations,no_context=no_context)


if __name__=="__main__":
    for job in sys.argv[1:] or ("common",):
        build(job)
