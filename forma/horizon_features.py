"""Features available at both proposal and deployment time."""
import ast,math
from collections import Counter
import numpy as np
from . import unified_search as u,unified_memory as m
from .horizon_sense import LABELS
from .paths import require

OPS=list(u.KERNELS)+["map_each","keep_each","choose","input","literal"]
OPS=list(dict.fromkeys(OPS))
OPID={v:k for k,v in enumerate(OPS)}


def measure(rows):
    a,_=m.describe(rows)
    return np.nan_to_num(np.clip(a,-30,30)).astype("float32")


def proposal(p,d):
    count=Counter(p.operations)
    x=[min(1.0,count.get(n,0)/2)for n in OPS]
    t=p.term
    used=len(t.uses)if t else sum(("x"+str(j))in p.text for j in range(d))
    x+=[p.score,p.cost/12.,len(p.text)/160.,used/max(1,d),len(set(p.operations))/10.,
        p.route=="memory",p.route=="compose",len(p.operations)/10.,t.depth/10 if t else p.cost/10.]
    return x


def label(ops):
    return [int(k in ops)for k in OPS]


def shape():
    d=len(measure([[[2],3],[[3],4]]))
    return d,len(OPS),len(OPS)+9,len(LABELS)
