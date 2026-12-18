"""Experimental two-example inference. No held outcomes, library names or release path."""
import numpy as np
from . import apprentice as a,focus_search as s,focus_confidence as c
from .paths import sha,require,read,MODELS

def load(folder,receipts):
    policy=read(receipts/"action-model.json")
    risk=read(receipts/"risk-model.json")
    prev=MODELS/"transfer"
    old=read(prev/"study.json")
    require(sha(a.__file__)==old["grammar"] and sha(s.__file__)==policy["runtime"]
        and sha(c.__file__)==risk["runtime"],"Runtime changed")
    for path,pin in [(folder/"actions.npz",policy["model"]),(folder/"rank.npz",risk["rank"]["sha"]),
                     (folder/"risk.npz",risk["risk"]["sha"]),(prev/"choice.npz",old["files"]["choice"]["weights"])]:
        require(sha(path)==pin,"Weights changed")
    return (c.load_policy(folder/"actions.npz"),a.Forest(folder/"rank.npz"),
            a.Forest(folder/"risk.npz"),a.Forest(prev/"choice.npz"))

def infer(rows,models,mode="focus",calls=()):
    policy,rank,risk,old=models
    rows=sorted(rows,key=s.canonical)
    terms,used=a.search(rows) if mode=="old"else s.propose(rows,policy,learned=mode=="focus")
    task=dict(programs=[t.source(len(rows[0][0]))for t in terms],used=used,probes=0,
              order=list(range(len(terms))),confidence=None,accept=False,question=None,query_cost=0)
    require(used<=420,"Cost exceeded")
    if not terms or mode=="plain":return task
    if mode=="old":
        scores=old.predict_proba(a.represent(terms,rows))[:,1]
        task.update(probes=len(a.probes(rows))*len(terms),confidence=float(scores.max()))
    else:
        z,n=c.describe(terms,rows,policy)
        scores=rank.predict_proba(z)[:,1]
        x=c.risk_inputs(scores,z,int(scores.argmax())).astype("f")
        conf=risk.predict_proba(x[None])[0,1]
        task.update(probes=n,confidence=float(conf),question=c.question(terms,scores,calls),
                    query_cost=len(calls)*len(terms))
    task.update(order=np.argsort(-scores,kind="stable").tolist(),accept=task["confidence"]>=.75)
    return task
