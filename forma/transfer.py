"""Learn a portable vocabulary of changes from previously grounded behavior.

A skill is a candidate relation with roles, views and ancestry. New directions
are fitted between observed effects and useful operations by reduced-rank
regression. They can be rediscovered after the underlying network changes.
Neither the directions nor a remembered plan can prove anything in a new case.
"""
from __future__ import annotations

from collections import Counter
import itertools
import json
import sys
import time
from functools import lru_cache

import numpy as np
from .paths import STUDY,MODELS,HUMAN,require,key,read,sha,save,canonical
from .mind import Mind,normalized,pack
from .concepts import Term,kind,same,arg,OPS,execute
from .imagine import Situation,propose,summary,relation,rerank_features,ATOMS
from .python_edge import functions


@lru_cache(maxsize=1)
def language():
    if str(STUDY) not in sys.path:
        sys.path.insert(0,str(STUDY))
    from machine import Local
    return Local()


def phrase(text,sensor=None):
    if not text or not text.strip():
        return np.zeros(384,dtype="f")
    sensor=sensor or language()
    from machine import words
    sequence=words(text.strip()[:4096])[:80]
    if not sequence:
        return np.zeros(384,dtype="f")
    try:
        x=sensor.encode(sequence)
    except ValueError:
        x=sensor.encode(sequence[:12])
    return normalized(np.asarray(x,dtype="f").mean(0))


def exposure(sit,brain):
    fields=[np.array(summary(c)+relation(c,sit.target))for c in sit.columns]
    pts=[sit.observe(arg(i))for i in range(sit.input_n)]
    v=brain.read("works",rerank_features(sit,pts)).latent
    return np.r_[sit.view,np.mean(fields,0),np.max(fields,0),np.mean(v,0),np.max(v,0)].astype("f")


def axes(measures,solutions):
    n=len(measures)
    u=measures.mean(0)
    inv=1/np.maximum(measures.std(0),.06)
    z=np.clip((measures-u)*inv,-5,5)
    y=solutions-solutions.mean(0)
    w=np.linalg.solve(z.T@z+np.eye(z.shape[1])*n*.095,z.T@y)
    # Directions have no fixed label. Retain the smallest set carrying 96% of the
    # fitted action variance, allowing dimensionality to grow with experience.
    _,s,r=np.linalg.svd(z@w,full_matrices=False)
    m=int(np.searchsorted(np.cumsum(s*s),.96*np.sum(s*s)))+1
    m=min(m,len(s))
    transform=w@r[:m].T
    return dict(mean=u,inverse=inv,axes=transform.astype("f"),eigen=s.astype("f"))


def latent(measures,params):
    v=np.clip((measures-params["mean"])*params["inverse"],-5,5)
    return normalized(v@params["axes"])


def roles(situation):
    return [dict(kind=kind(x[0]),profile=list(relation(x,situation.target)))for x in situation.columns]


def operation(t):
    return np.array([sum(c.name==n for c in t.parts())/t.size for n in OPS],dtype="f")


def record(sit,t,proof,role="observed"):
    return dict(id=t.identity,relation=t.code,roles=roles(sit),result=kind(sit.target[0]),origin=role,
                ancestry=proof,authority=None)


def permutations(old,new,width=16):
    # Beam assignment of participant roles. No project names or task ids enter the cost.
    if len(old)>len(new):
        return []
    choices=[(0.,())]
    for a in old:
        proposed=[]
        for cost,slots in choices:
            for i,b in enumerate(new):
                if i not in slots and a["kind"]==b["kind"]:
                    delta=np.abs(np.array(a["profile"])-np.array(b["profile"])).mean()
                    proposed.append((cost+float(delta),slots+(i,)))
        choices=sorted(proposed)[:width]
    return choices


def bind(rec,links):
    t=Term.read(rec["relation"])
    require(t.identity==rec["id"],"Wrong skill body")
    return t.substitute([arg(j)for j in links])


def usable(t):
    if not t.uses or not t.args or t.size>24:
        return False
    # Lifelong library carries only primitive constants present in the base vocabulary.
    return all(x.name!="literal" or any(same(x.atom,a)for a in ATOMS)for x in t.parts())


class Library:
    def __init__(self,root=MODELS,name="concepts"):
        path=root/(name+".npz")
        self.meta=read(path.with_suffix(".json"))
        require(self.meta["weights"]==sha(path),"Stale concept directions")
        self.records=self.meta["records"]
        with np.load(path,allow_pickle=False)as data:
            self.data={k:data[k]for k in data.files}
        self.embeddings=latent(self.data["measurements"],self.data)
        self.words=normalized(self.data["words"]-self.data["words"].mean(0))
        self.raw=normalized((self.data["measurements"]-self.data["mean"])*self.data["inverse"])
        require(len(self.records)==len(self.embeddings)==len(self.words),"Missing vocabulary")

    def suggest(self,brain,sit,phrase_view=None,recent=(),limit=12,method="full"):
        available=roles(sit)
        output=kind(sit.target[0])
        if method=="off":
            return [],[]
        observed=exposure(sit,brain)
        raw=((observed-self.data["mean"])*self.data["inverse"])
        base=self.raw@normalized(raw)
        learned=self.embeddings@latent(observed,self.data)
        verbal=(self.words@normalized(phrase_view-self.data["words"].mean(0))
                if phrase_view is not None and np.linalg.norm(phrase_view)>0 else np.zeros(len(base)))
        # A model version changes the meaning of its coordinates.
        same_model=self.meta["model"]==brain.identity
        if not same_model:
            base=learned=np.zeros(len(base))
        scores=.3*base+.7*learned+.38*verbal
        if method=="raw":
            scores=base
        if method=="nonverbal":
            scores=.3*base+.7*learned
        if method=="words":
            scores=verbal
        ranked=[]
        source=[(self.records[i],float(scores[i]),"general")for i in np.argsort(-scores)[:100]]
        for k,r in enumerate(reversed(recent[-40:])):
            source.append((r,.84/(1+.08*k),"episodic"))
        for r,weight,scope in source:
            if r["result"]!=output:
                continue
            for difference,slots in permutations(r["roles"],available)[:3]:
                t=bind(r,slots)
                benefit=weight-difference/max(1,len(slots))-.009*t.size
                ranked.append((benefit,t,slots,scope,r))
        ranked.sort(key=lambda t:(-t[0],t[1].size,t[1].identity))
        seen=set()
        found=[]
        reasons=[]
        for score,t,slots,scope,r in ranked:
            if t.identity in seen:
                continue
            found.append(t.code)
            seen.add(t.identity)
            reasons.append(dict(plan=t.identity,source=r["ancestry"],scope=scope,roles=list(slots),
                                score=score,prior=r["id"],verified_here=False))
            if len(found)==limit:
                break
        return found,reasons

    def cue(self,phrase_view,n=4):
        if not np.linalg.norm(phrase_view):
            return []
        closeness=self.words@normalized(phrase_view-self.data["words"].mean(0))
        seen=set()
        out=[]
        for i in np.argsort(-closeness):
            r=self.records[i]
            if r["id"] in seen:
                continue
            out.append(dict(hypothesis=r["relation"],similarity=float(closeness[i]),source=r["ancestry"],
                            open=True))
            seen.add(r["id"])
            if len(out)==n:
                break
        return out


def build():
    from .experience import tasks
    model=Mind()
    subjects={s["id"]:s for s in tasks() if s["eligible"] and s["split"]=="fit"}
    signals=[]
    terms=[]
    words=[]
    records=[]
    src=HUMAN/"raw/mbpp.jsonl"
    start=time.monotonic()
    for line in src.read_text("utf8").splitlines():
        task=json.loads(line)
        s=subjects.get(task["task_id"])
        if not s:
            continue
        sit=Situation(s["rows"])
        f=next((x for x in functions(task["code"]) if x.name==s["name"] and x.term),None)
        t=None
        if f and len(f.parameters)==sit.input_n and usable(f.term):
            candidate=sit.observe(f.term)
            if candidate and candidate.matches:
                t=candidate.t
        role="training source and observations"
        if not t:
            results=propose(model,sit,budget=150,depth=3,width=13,max_matches=6)
            plans=[p.t for p in results.matches if usable(p.t)]
            if not plans:
                continue
            t=min(plans,key=lambda t:t.size)
            role="fitted to training observations"
        records.append(record(sit,t,"mbpp/fit/"+str(s["id"]),role))
        signals.append(exposure(sit,model))
        terms.append(operation(t))
        words.append(phrase(s["prompt"]))
        if len(terms)%25==0:
            print(len(terms),"skills",flush=True)
    require(len(records)>5,"Insufficient observed behaviors")
    x=np.stack(signals)
    y=np.stack(terms)
    brain=axes(x,y)
    f=MODELS/"concepts.npz"
    pack(f,**brain,measurements=x,words=np.stack(words))
    summary=dict(archive=sha(src),model=model.identity,weights=sha(f),skills=len(records),
                 unique=len({r["id"]for r in records}),directions=brain["axes"].shape[1],
                 source=dict(Counter(r["origin"]for r in records)))
    save(f.with_suffix(".json"),dict(**summary,records=records))
    print(summary,round(time.monotonic()-start,1),flush=True)


if __name__=="__main__":
    build()
