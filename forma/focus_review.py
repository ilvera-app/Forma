"""Rank without access to the project checks, then record why a proposed program failed."""
import numpy as np
from . import focus_fast as f,focus_correct as r,focus_confidence as c,focus
from .paths import sha,read,require,canonical

def load(folder,receipts):
    policy,rank,risk,_=focus.load(folder,receipts)
    pin=read(receipts/"within.json")
    require(pin["model"]==sha(folder/"within.npz")and pin["runtime"]==sha(r.__file__)
            and sha(f.__file__)==read(receipts/"speed.json")["engine"],"Changed model")
    return policy,rank,risk,c.load_policy(folder/"within.npz")

def predict(rows,models):
    policy,rank,risk,within=models
    rows=sorted(rows,key=canonical)
    terms,n=f.propose(rows,policy)
    programs=[t.source(len(rows[0][0]))for t in terms]
    record=dict(programs=programs,used=n,confidence=None,simple=list(range(len(terms))),focus=[],within=[])
    if not terms:return record
    x,_=c.describe(terms,rows,policy)
    scores=rank.predict_proba(x)[:,1]
    uncertainty=c.risk_inputs(scores,x,int(scores.argmax())).astype("f")
    features,_=r.inputs(terms,rows,policy)
    a=r.predict(features,within)
    record.update(focus=np.argsort(-scores,kind="stable").tolist(),within=np.argsort(-a,kind="stable").tolist(),
        confidence=float(risk.predict_proba(uncertainty[None])[0,1]))
    return record

def screen(order,observations):
    # A missing check blocks a proposal but is not a disproof.
    failures=[]
    for j in order:
        flags=observations[j]
        if flags and all(v is True for v in flags):return j,failures
        failures.append(dict(index=j,refuted=False in flags,call=flags.index(False)if False in flags else None))
    return None,failures
