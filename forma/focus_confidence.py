"""Prediction of survival from counterfactual effects and from how a candidate was found."""
import math
from collections import Counter
import numpy as np
from . import apprentice as a,focus_search as s
from .paths import key,canonical,require
from .concepts import same
from .reason import nearby


def experiment(t,x):
    try:return t.call(x)
    except a.ERRORS:return None


def contrasts(rows):
    canonical_rows=sorted(rows,key=canonical)
    old={canonical(x)for x,_ in canonical_rows}
    by_role=[]
    for i in range(len(rows[0][0])):
        bucket=[]
        for j in range(6):
            for args,target in canonical_rows:
                cases=nearby(args[i])
                if j>=len(cases):continue
                q=list(args);q[i]=cases[j]
                h=canonical(q)
                if h in old:continue
                old.add(h)
                bucket.append((q,i,target))
        by_role.append(bucket)
    return [b[i]for i in range(12)for b in by_role if len(b)>i][:24]


def describe(terms,rows,policy):
    probes=contrasts(rows)
    effects=[[experiment(t,x)for x,_,_ in probes]for t in terms]
    signatures=[[canonical(v)for v in col]for col in effects]
    pop=[Counter(x)for x in zip(*signatures)]
    eq=Counter(map(tuple,signatures))
    shape=s.features(rows)
    is_goal={a.tag(v)for _,v in rows}
    states={canonical(v)for _,v in rows}
    role,outer=s.weights(policy,shape)
    m=max(1,len(probes));n=len(terms);d=len(rows[0][0])
    def describe_one(j):
        t=terms[j]
        outs=effects[j]
        active=[(k,v)for k,v in enumerate(outs)if v is not None]
        signature=signatures[j]
        distinct=len({canonical(v)for k,v in active})
        varied=Counter(probes[k][1] for k,v in active if not same(v,probes[k][2]))
        change=len(varied)
        freq=[p[v]/n for p,v in zip(pop,signature)]
        def nested(x):
            if x.args:
                yield s.IDS[x.name]
                for child in x.args:yield from nested(child)
        ids=list(nested(t))
        idx=ids[0]if ids else None
        weighted=[role[h]for h in ids]or[0.]
        numeric=[math.log1p(abs(v))for k,v in active if type(v)in (int,float)]
        words=[len(v)for k,v in active if type(v)in (str,list)]
        overlap=[sum(same(v,probes[k][0][b])for k,v in active)/m for b in range(d)]
        tokens=[len(set(t.roles)),len(t.roles)/d,t.size,len(t.text),len(t.args),len(set(ids)),
            len(set(ids))==len(ids),d,n,len(states),j,j/n,j==0,1/(1+j),len(rows),
            len(active)/m,distinct/m,distinct/max(len(active),1),eq[tuple(signature)]/n,
            sum(canonical(v)in states for k,v in active)/m,change,change/d,change==len(t.roles),
            sum(varied.values())/m,max(varied.values(),default=0)/m,
            sum(a.tag(v)in is_goal for k,v in active)/m,
            sum(freq)/m,min(freq,default=0),max(freq,default=0),max(overlap),sum(overlap),
            max(numeric,default=0),max(words,default=0),len(set(words)),len(set(numeric)),
            max(weighted),min(weighted),sum(weighted)/len(weighted),
            role[idx]if ids else 0.,outer[idx]if ids else 0.,
            int(idx==int(outer.argmax())),sum(outer>outer[idx])if ids else len(outer)]
        tokens.extend(float(h in ids)for h in range(len(s.NAMES)))
        tokens.extend(float(h==idx)for h in range(len(s.NAMES)))
        return tokens
    x=np.array([describe_one(j)for j in range(n)],dtype="f")
    brief=x[:,:42]
    pooled=np.tile(np.r_[brief.mean(0),brief.max(0),shape[:44]],(n,1))
    return np.hstack((x,pooled,brief-brief.mean(0))).astype("f"),len(probes)*n


def load_policy(f):
    with np.load(f,allow_pickle=False)as data:return {k:data[k]for k in data.files}


def risk_inputs(scores,features,j):
    # A decision is not a uniformly random alternative. Train risk after selection.
    p=float(scores[j])
    other=np.delete(scores,j)
    return np.r_[p,p-max(other,default=0.),scores.mean(),scores.std(),len(scores),
            scores[0],int(j==0),features[j,:42]]


def question(terms,weights,calls):
    if not calls:return None
    estimates=[]
    for x in calls:
        results=[experiment(t,x)for t in terms]
        bins=Counter()
        for v,w in zip(results,weights):
            if v is not None:bins[canonical(v)]+=float(w)
        q=sum(bins.values())
        score=(q*q-sum(a*a for a in bins.values()))
        estimates.append(score)
    return int(np.argmax(estimates))
