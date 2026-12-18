"""Read-only trial. Intent proposes an owner. Additional checks can disprove a proposal."""
import argparse,json,re
from pathlib import Path
import numpy as np
from . import focus_review as review,focus_intent as fi,apprentice as a,lab
from .intent import providers,test_examples
from .project import Project
from .imagine import Situation
from .transfer import phrase,language
from .paths import HOME,STATE,sha,read,key,require
from .tryout import verify

WEIGHTS=STATE/"focus"
RECEIPTS=HOME/"results/focus"

def locate(request,candidates):
    require(1<=len(candidates)<=500 and 0<len(request.strip())<=4096,"Unsupported request")
    names=sorted(candidates,key=lambda k:key(["candidate",k]))
    if len(names)==1:return [dict(symbol=names[0],score=None)],False
    pin=read(RECEIPTS/"intent-model.json")
    f=WEIGHTS/"intent.npz"
    require(sha(fi.__file__)==pin["features"]and sha(f)==pin["model"],"Changed intent")
    labels=[re.sub(r"(?<=[a-z])([A-Z])",r"_\1",k).lower()for k in names]
    text=" ".join(request.split())
    docs=[re.split(r"(?<=[.!?])\s",text)[0],text]
    sensor=language()
    nv=np.asarray([phrase(k.strip("_").replace("_"," "),sensor)for k in labels],dtype="f")
    tv=np.asarray([phrase(t,sensor)for t in docs],dtype="f")
    x,_,_=fi.features(labels,docs,nv,tv)
    scores=a.Forest(f).predict_proba(x.reshape(-1,x.shape[-1]))[:,1].reshape(x.shape[:2])
    ranked=[dict(symbol=names[j],score=float(scores[1,j]))for j in np.argsort(-scores[1],kind="stable")]
    return ranked,bool(scores[0].argmax()!=scores[1].argmax())

def check(programs,rows):
    calls=[[lab.literal(a)for a in x]for x,y in rows]
    replies,cost=lab.execute(programs,"compute",calls,mode="exact",size=36,exact_types=True)
    records=[]
    for text,reply in zip(programs,replies,strict=True):
        from .paths import digest
        require(reply.source==digest(text.encode())and key(reply.calls)==key(calls),"Wrong replay")
        flags=[a.same(v["value"],lab.literal(y))if v["ran"]else None for v,(_,y)in zip(reply.results,rows)]
        records.append(flags if len(flags)==len(rows)else [None]*len(rows))
    return records,cost

def propose(rows,bank):
    Situation(rows)
    require(3<=len(rows)<=128 and len(rows[0][0])<=4,"Need two examples plus a separate check")
    require(len({key(x)for x,y in rows})==len(rows),"Repeated call")
    result=review.predict(rows[:2],bank)
    ts=result["programs"]
    out=dict(status="hold",attempts=result["used"],candidates=len(ts),checks=len(rows)-2,
             uncalibrated_score=result["confidence"],scope="Examples only. No patch or authorization.")
    if not ts:return dict(out,reason="No matching program")
    flags,cost=check(ts,rows)
    out.update(guest=cost["receipt"])
    chosen,failed=review.screen(result["within"],flags)
    out["rejected"]=[dict(f,example=rows[f["call"]]if f["refuted"]else None)for f in failed]
    if chosen is None:return dict(out,reason="No candidate survived independent checks")
    out.update(function=ts[chosen],replay=verify(ts[chosen],rows))
    if not out["replay"]["ok"]:return dict(out,reason="Individual replay failed")
    others={result[t][0]for t in ("simple","focus","within")}
    out["other_surviving_top_choices"]=sum(j!=chosen and all(flags[j])for j in others)
    if out["other_surviving_top_choices"]:return dict(out,reason="Competing programs remain")
    return dict(out,status="research preview")

def explore(project,request,protected):
    defs=providers(project)
    ranked,split=locate(request,[n for n in defs if not n.startswith(("_","test_"))])
    name=ranked[0]["symbol"]
    out=dict(status="hold",project=project.name,revision=project.revision,ranking=ranked[:5],
             intent_unconfirmed=True,external_changes=0,authority=None)
    if split:return dict(out,reason="Short and full requests disagree")
    if len(defs[name])!=1 or defs[name][0]in protected:return dict(out,reason="Ambiguous or protected owner")
    path=defs[name][0]
    data=list(test_examples(project,{name},defs))
    if not data or any(p["owner"]!=path for _,_,_,p in data):return dict(out,reason="Missing or ambiguous evidence")
    rows=list({key([x,y]):[x,y]for _,x,y,_ in data}.values())
    if not 3<=len(rows)<=128:return dict(out,reason="Need 3 to 128 distinct observations")
    out.update(path=path,evidence=[p for _,_,_,p in data])
    out.update(propose(rows,review.load(WEIGHTS,RECEIPTS)))
    return out

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project",type=Path);parser.add_argument("request")
    parser.add_argument("--protect",action="append",default=[])
    args=parser.parse_args()
    p=Project.scan(args.project)
    require(set(args.protect)<=set(p.files),"Unknown protected path")
    report=explore(p,args.request,args.protect)
    require(Project.scan(args.project,p.name,p).revision==p.revision,"Project changed")
    print(json.dumps(report,indent=2))
if __name__=="__main__":
    try:main()
    except (ValueError,TypeError,SyntaxError,KeyError,OSError)as e:raise SystemExit("Stopped · "+str(e))
