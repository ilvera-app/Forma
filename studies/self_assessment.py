"""Learn to challenge proposals. Training, question selection, response and grade are separate."""
from __future__ import annotations

import io,sys,time,itertools,math,random
from collections import Counter
import numpy as np

from forma import doubt,targets
from forma.imagine import Situation
from forma.concepts import Term,execute,shape,same,canonical
from forma.probe import Interface
from forma.paths import HOME,STATE,seal,sha,read,key,digest,require
from .separate_instruments import load,roster
from .portfolio import engine,collect
from .instruments import HOMEQ,OUT,PROTOCOL

WEIGHTS=HOMEQ/"calibration.npz"
RISK=("learned","size","earlier","disagreement","undefined","average")
SELECTION=("learned","disagreement","diverse","random")
POLICIES=["previous","smallest","learned"]+["ask_"+k for k in SELECTION]


def compatible(v,y):return v is not None and same(v,y)


def unpack(d):
    return [Term.read(a["term"])for a in d["options"]]


def simple(s,rows):
    values=s["assessment"]["predictions"]
    options=s["options"]
    terms=unpack(s)
    earlier=np.array([1.-float(a["confidence"])for a in options])
    risk=np.stack([[1-sum(same(x,y)for x in r)/len(r)for y in r]for r in values])
    a=np.stack([np.asarray([math.log1p(t.size)for t in terms]),earlier,risk.mean(0),
                 np.mean([[v is None for v in x]for x in values],axis=0)],axis=1)
    return a


def fit():
    cohort,manifest=collect("fit")
    aggregate={k:[]for k in ["risk","calls","later","errors","weights","baseline"]}
    chosen=[]
    for row,s in cohort:
        if not s["options"]:continue
        obs=load("fit",row,"inputs")
        questions=load("fit",row,"instrument")["values"]
        later=load("fit",row,"sealed")
        inputs,target=zip(*later)
        terms=unpack(s)
        a=s["assessment"]
        x,q=a["features"],a["calls"]
        v=np.asarray([[not compatible(u,y) for u in replies]for replies,y in
                        zip(a["predictions"],questions,strict=True)]).T.astype("f")
        bad=[]
        for t in terms:
            responses=execute(t,inputs)
            good=bool(responses)and all(same(v,y)for v,y in zip(responses,target,strict=True))
            bad.append(float(not good))
        chosen.append(bad[0])
        aggregate["risk"].extend(x)
        aggregate["calls"].extend(q)
        aggregate["later"].extend(bad)
        aggregate["errors"].extend(v)
        aggregate["weights"].extend([1./len(terms)]*len(terms))
        aggregate["baseline"].extend(simple(s,obs))
    d={k:np.asarray(v,dtype="d")for k,v in aggregate.items()}
    y=d["later"]
    z=d["errors"]
    weight=d["weights"]
    interventions=d["calls"]
    trainer=doubt.fit_risk
    core=trainer(d["risk"],y,weight,22.)
    query=trainer(interventions.reshape(-1,interventions.shape[2]),z.ravel(),np.repeat(weight,z.shape[1]),42.)
    w={"risk_"+k:v for k,v in core.items()}
    w.update({"observe_"+k:v for k,v in query.items()})
    for j,k in enumerate(RISK[1:-1]):
        p=trainer(d["baseline"][:,j,None],y,weight,2.)
        w.update({k+"_"+s:v for s,v in p.items()})
    w["average"]=float(np.mean(chosen))
    stream=io.BytesIO()
    np.savez_compressed(stream,**w)
    if not WEIGHTS.exists():
        with WEIGHTS.open("xb")as f:f.write(stream.getvalue())
    require(sha(WEIGHTS)==digest(stream.getvalue()),"Preserve the earlier weights")
    scores=dict(behavior=sha(WEIGHTS),fit=manifest,visible=len(cohort),offered=len(chosen),
               options=len(y),unseen=z.shape[1],averaged=float(np.mean(chosen)),code=sha(__file__))
    print(scores,seal(OUT/"trained.json",scores),flush=True)


def model():
    data=read(OUT/"trained.json")
    require(data["code"]==sha(__file__)and data["behavior"]==sha(WEIGHTS),"Weight provenance changed")
    with np.load(WEIGHTS,allow_pickle=False)as f:
        return {k:f[k]for k in f.files}


def proposals(s,inputs,w):
    a=s["assessment"]
    terms=unpack(s)
    x,q=np.asarray(a["features"]),np.asarray(a["calls"])
    base=simple(s,inputs)
    risk,post=doubt.result(w,x,q)
    previous=0
    shortest=min(range(len(terms)),key=lambda i:(terms[i].size,i))
    candidate=int(np.argmin(risk))
    forecasts=dict(learned=float(risk[0]),average=float(w["average"]))
    for j,k in enumerate(RISK[1:-1]):
        params={a.removeprefix(k+"_"):v for a,v in w.items()if a.startswith(k+"_")}
        forecasts[k]=float(doubt.predict(params,base[:1,j,None])[0])
    past=[x for x,y in inputs["examples"]]
    available=inputs["queries"]
    # A structural distance control, with no training or exposure to outcomes.
    dist=[sum(doubt.separation(x,past)[:9])for x in available]
    table=a["predictions"]
    split=[doubt.information(v)for v in table]
    rng=random.Random("one-"+key(inputs))
    def choose(method):
        if method=="random":return rng.randrange(len(available))
        score={"disagreement":split,"diverse":dist,"learned":post[previous].tolist()}[method]
        return max(range(len(available)),key=lambda j:(score[j],dist[j],-j))
    selected={k:choose(k)for k in SELECTION}
    return dict(estimates=forecasts,guesses=selected,known=previous,smallest=shortest,candidate=candidate,
                learned_risk=risk.tolist(),order=post[previous].tolist(),hypotheses=len(terms),
                confidence=s["options"][0]["confidence"],keys=key([t.code for t in terms]))


def choose(part):
    cases,pins=collect(part)
    w=model()
    plans={}
    for row,s in cases:
        query=load(part,row,"inputs")
        if s["options"]:
            choice=proposals(s,query,w)
            plans[row["owner"]]=dict(task=key(query),choice=choice)
    subset=len(plans)//3
    ranked={}
    for k in RISK:
        # Break ties only with a digest of the evidence available before a new answer.
        ranking=sorted(plans,key=lambda t:(-plans[t]["choice"]["estimates"][k],plans[t]["task"]))
        ranked[k]=ranking[:subset]
    schedule=dict(choices=plans,model=sha(WEIGHTS),subjects=pins,review=ranked,
                  cost=subset,script=sha(__file__),methods=POLICIES)
    print(part,len(plans),subset,seal(OUT/f"choices-{part}.json",schedule),flush=True)


def check(part):
    jobs,pins=collect(part)
    f=OUT/f"choices-{part}.json"
    choices=read(f)
    require(choices["subjects"]==pins and choices["model"]==sha(WEIGHTS)and choices["script"]==sha(__file__),
              "Plans changed")
    return jobs,choices,sha(f)


def question(part):
    jobs,choices,identity=check(part)
    new={}
    for row,s in jobs:
        who=row["owner"]
        if not s["options"]:continue
        binding=choices["choices"][who]
        initial=binding["choice"]
        visible=load(part,row,"inputs")
        require(binding["task"]==key(visible),"Unbound question")
        answers=load(part,row,"instrument")
        require(answers["origin"]==row["source"],"Wrong interface")
        questions=visible["queries"]
        values=answers["values"]
        survivors={"previous":0,"smallest":initial["smallest"],"learned":initial["candidate"]}
        details={}
        for policy in SELECTION:
            # One independent history per policy, exactly one answer seen by each.
            i=initial["guesses"][policy]
            device=Interface(row["source"],questions,values,answers["origin"])
            observation=device.observe(i)
            require(device.used=={i}and observation.case==key(questions[i]),"Invalid question")
            options=s["assessment"]["predictions"][i]
            explanations=[j for j,v in enumerate(options)if compatible(v,observation.answer)]
            survivors["ask_"+policy]=explanations[0]if explanations else None
            details[policy]=dict(index=i,receipt=observation.record,unsupported=options[0]is None,
                          rejected=0 not in explanations,observation=key(observation.summary()))
        new[who]=dict(selection=survivors,questions=details)
    print(part,seal(OUT/f"replies-{part}.json",dict(pin=identity,decisions=new)),flush=True)



if __name__=="__main__":
    if sys.argv[1]=="fit":fit()
    elif sys.argv[1]=="choose":choose(sys.argv[2])
    elif sys.argv[1]=="question":question(sys.argv[2])
