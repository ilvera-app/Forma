"""A common action bank, with controlled changes to the information available at decision time."""
from __future__ import annotations

import ast
import copy
from dataclasses import dataclass
from collections import Counter
import itertools
import math
import random
import time

import numpy as np

from . import lab,repair,failure
from .amend import Program
from .families import families
from .paths import canonical,digest,require,key
from .probe import Interface

POLICIES={"discovered":"active","observed":"active","denoise":"active","simple":"active","random":"active",
          "initial":"none","ordered":"ordered"}


def vector(x):
    v=[float(type(x)is t)for t in (int,bool,float,str,list,dict)]
    flags=[float(not x),failure.numeric(x)]
    values=[t for t in x if type(t)in(int,float)]if type(x)is list else []
    if type(x)in(list,str):
        flags.extend([len({key(y)for y in x})/max(1,len(x)),float(lab.equal(x,x[::-1]))])
    else:flags.extend([0.,0.])
    if values:
        flags.extend([failure.numeric(min(values)),failure.numeric(max(values)),sum(t<0 for t in values)/len(values)])
    else:flags.extend([0.,0.,0.])
    return v+flags


def diverse(observed,available,n):
    """Choose distinct paths in the full observed response space, without consulting gold outputs."""
    entries=observed.results
    require(len(entries)==len(observed.calls),"Missing forecasts")
    lines=sorted({int(k)for v in entries for k in v["lines"]})
    features=[]
    for args,row in zip(observed.calls,entries,strict=True):
        counts={int(k):int(v)for k,v in row["lines"].items()}
        x=[v for arg in args for v in vector(arg)]
        z=[math.log1p(counts.get(k,0))for k in lines]+[int(k in counts)for k in lines]
        y=vector(row["value"])+[float(not row["ran"]),math.log1p(row["effort"])]
        features.append(x+z+y)
    X=np.asarray(features,dtype="d")
    X=(X-X.mean(0))/np.maximum(.3,X.std(0))
    k=X@X.T/max(1,X.shape[1])
    dist=np.maximum(0.,np.diag(k)[:,None]+np.diag(k)-2*k)
    gram=np.exp(-dist/.45)+k
    selected=list(range(len(entries)-available))
    todo=list(range(len(selected),len(entries)))
    picked=[]
    start=len(selected)
    for _ in range(min(n,len(todo))):
        cross=gram[np.ix_(selected,todo)]
        train=gram[np.ix_(selected,selected)]
        posterior=np.diag(gram)[todo]-(cross*np.linalg.solve(train+.04*np.eye(len(selected)),cross)).sum(0)
        i=int(np.argmax(np.round(posterior,7)))
        j=todo.pop(i)
        selected.append(j)
        picked.append(j-start)
    return picked


def order(ids,scores,tolerance=1.e-4):
    """A stable address decides within a group of effectively tied scores."""
    values=sorted(ids,key=lambda i:(-scores[i],i))
    result=[]
    buffer=[]
    last=None
    for i in values:
        if last is not None and last-scores[i]>tolerance:
            result.extend(sorted(buffer))
            buffer=[]
        last=scores[i]
        buffer.append(i)
    result.extend(sorted(buffer))
    return result


def truncate(trace,positions):
    calls=[trace.calls[i]for i in positions]
    outcomes=[trace.results[i]for i in positions]if trace.results else []
    return lab.Batch(trace.source,trace.name,calls,outcomes,trace.origin)


def proposals(source,name,trace,wanted,cap,*,requirements=(),bindings=()):
    profile=lab.coverage(trace,wanted)
    ranks=("learned_trace","structural","random")
    base,_,work=repair.propose(source,name,profile,repair.teacher(),requirements=requirements,
                            bindings=bindings,maximum=2500,methods=ranks)
    keys=sorted(base)
    if not keys:return {},{k:[]for k in POLICIES},{},work
    program=Program(source,name)
    scores={}
    if trace.results:
        X=failure.describe(program,trace,wanted,[base[i]for i in keys])
        logits=failure.decoder().read("repair",X).logits
    else:
        logits=np.zeros(len(keys),dtype="f")
    for j,k in enumerate(keys):
        item=base[k]
        earlier=item.number("learned_trace")
        scores[k]=dict(denoise=earlier,observed=float(logits[j])+.65*earlier,
                      simple=item.number("structural"))
    prior={k:order(keys,{i:scores[i][k]for i in keys})[:cap]for k in ("observed","denoise","simple")}
    shuffled=list(keys)
    random.Random(int(key([repair.approved(source),"independent"])[:8],16)).shuffle(shuffled)
    prior["random"]=shuffled[:cap]
    allowance=cap//4
    first=prior["observed"][:cap-allowance]
    extensions,notes=families().edits(source,name,profile,trace,wanted,allowance,
                            blocked={repair.approved(base[u].source)for u in first},
                            requirements=requirements,bindings=bindings)
    included=[]
    for option in extensions:
        if option.id not in base:
            base[option.id]=option
        included.append(option.id)
    prior["discovered"]=list(dict.fromkeys(first+included+prior["observed"]))[:cap]
    prior["initial"]=prior["ordered"]=prior["discovered"]
    retained={i:base[i]for i in sorted({i for choices in prior.values()for i in choices})}
    work.update(discovered=len(included),union=len(retained),available=len(keys))
    return retained,prior,dict(learned=notes,scores={k:scores[k]for k in retained if k in scores}),work


def receive(rows,available,reader,trace,n):
    # All question indices are fixed before opening any response.
    if not available or n==0:
        return {"none":rows,"active":rows,"ordered":rows},{}
    offsets=diverse(trace,len(available),n)if trace.results else list(range(min(n,len(available))))
    selected={"active":offsets,"ordered":list(range(min(n,len(available))))}
    result=dict(none=rows)
    receipts={}
    for mode,indices in selected.items():
        tool=reader()
        require(isinstance(tool,Interface)and key(tool.calls)==key(available),"Wrong observer interface")
        values=list(rows)
        receipts[mode]=[]
        for j in indices:
            receipt=tool.observe(j)
            require(receipt.origin==tool.origin and receipt.case==key(available[j]),"Lost question binding")
            values.append([available[j],receipt.answer])
            receipts[mode].append(dict(index=j,source=receipt.summary()))
        result[mode]=values
    return result,receipts



def challenge(source,name,rows,*,available=(),reader=None,call_limit=6,budget=64,requirements=(),bindings=(),
              strategy=None):
    """Make decisions using only granted observations. Return one proof trail per selection."""
    require(1<=budget<=120 and 0<=call_limit<=24 and len(available)<=48,"Invalid challenge size")
    start=clock=time.perf_counter()
    timing={}
    def step(tag):
        nonlocal clock
        now=time.perf_counter()
        timing[tag]=1000*(now-clock)
        clock=now
    lab.limits(source,name)
    inputs,wanted=repair.observations(rows)
    require(not {key(a)for a in inputs}&{key(a)for a in available},"Duplicate public call")
    (full,),meter=lab.execute([source],name,[*inputs,*available],mode="trace",maximum=780)
    trace=truncate(full,list(range(len(inputs))))
    if not full.results:
        (trace,),_=lab.execute([source],name,inputs,mode="trace",maximum=780)
    commitments=key([trace.summary(),full.summary()])
    step("observe")
    bank,ranks,priors,work=proposals(source,name,trace,wanted,budget,
                                      requirements=requirements,bindings=bindings)
    methods=dict(POLICIES if strategy is None else {k:POLICIES[k]for k in strategy})
    if not available:
        methods={k:"none" for k in methods}
    ranks={k:ranks[k]for k in methods}
    schedule=key([ranks,sorted([k,repair.approved(v.source)]for k,v in bank.items())])
    step("propose")
    views,records=receive(rows,available,reader,full,call_limit)
    step("inquire")
    decisions={}
    proofs={}
    selected={}
    results={}
    for mode in ("none","active","ordered"):
        controls=[k for k,m in methods.items()if m==mode]
        if not controls:continue
        obs=views[mode]
        calls,labels=repair.observations(obs)
        (old,),baseline=lab.execute([source],name,calls,mode="exact")
        fail=old.flags(labels)
        reason=None
        if not old.results and old.origin["state"]!="limit":
            reason="Original could not be measured"
        elif old.matched(labels):
            reason="No exposed failure"
        order_calls=sorted(range(len(calls)),key=lambda i:fail[i])
        order_inputs=[calls[i]for i in order_calls]
        order_labels=[labels[i]for i in order_calls]
        statuses={}
        proof_bank={}
        limited={}
        exact={}
        costs=[]
        def attempt(keys):
            if not keys:return
            outcomes,charge=lab.execute([bank[i].source for i in keys],name,order_inputs,
                mode="limited",expected=order_labels,maximum=850,size=32)
            costs.append(charge)
            for k,entry in zip(keys,outcomes,strict=True):
                require(repair.approved(bank[k].source)==entry.source,"Changed hypothesis")
                limited[k]=entry
        if not reason:
            # Evaluation results are not transferred between histories with different information.
            ids=sorted({k for m in controls for k in ranks[m]})
            attempt(ids)
            accepted=[k for k in ids if limited[k].matched(order_labels)]
            if accepted:
                versions=[bank[k].source for k in accepted]
                replies,charge=lab.execute(versions,name,calls,mode="exact",size=16)
                costs.append(charge)
                for k,receipt in zip(accepted,replies,strict=True):
                    require(receipt.source==repair.approved(bank[k].source) and receipt.calls==calls,
                            "Incorrect observation scope")
                    exact[k]=receipt
        for method in controls:
            candidates=ranks[method]
            eligible=[k for k in candidates if k in exact and exact[k].matched(labels)]
            choice=eligible[0]if eligible else None
            if choice:
                selected[choice]=bank[choice].source
                proof_bank[choice]=exact[choice].summary()
            decisions[method]=dict(confirmation=choice,mode=mode,observations=key(obs),
                     digest=repair.approved(bank[choice].source)if choice else None,issued=bool(choice),
                     options=len(candidates),tested=sum(k in limited for k in candidates),valid=len(eligible),
                     position=1+candidates.index(choice)if choice else None,
                     outside=sum(not limited[k].results or any(y["error"]=="_Over"for y in limited[k].results)
                                for k in candidates if k in limited),
                     discovered=choice in priors.get("learned",{}),
                     questions=len(obs)-len(rows),cause=reason or ("Public tests matched"if choice else
                     "No qualifying change"),agreement="public calls only",permission=None)
        proofs[mode]=dict(scope=key(obs),counter=old.summary(),visible=labels,granted=calls,confirmation=proof_bank,
                        order=order_calls,versions=len(limited),effort=costs,initial=baseline,
                        limited=key({k:v.summary()for k,v in limited.items()}),
                        reviewed=key({k:v.summary()for k,v in exact.items()}))
        step(mode)
    timing["total"]=(time.perf_counter()-start)*1000
    return dict(source=repair.approved(source),goal=name,choice=decisions,submitted=selected,profile=work,
                method=priors,ordered=ranks,commitment=schedule,original=commitments,queries=records,proof=proofs,
                versions={k:dict(edit=bank[k].action.brief(),source=repair.approved(bank[k].source))for k in
                                 sorted({x for seq in ranks.values()for x in seq})},
                available=key(available),cost=meter,timing=timing)
