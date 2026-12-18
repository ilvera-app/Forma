"""Opt-in transfer experiment. No test corpus or external code is loaded by the predictor."""
from __future__ import annotations

import argparse,ast,json,re
from collections import defaultdict
import numpy as np
from . import apprentice,identify,lab
from .concepts import same
from .imagine import Situation
from .intent import providers,test_examples
from .paths import MODELS,sha,key,read,require
from .project import Project
from .transfer import phrase

PIN="76ff10a2bde07776ef2392966d60e2eeab2c7ffc832107a0d8659981869f8043"


def models():
    folder=MODELS/"transfer"
    require(sha(folder/"study.json")==PIN,"Unexpected study weights")
    receipt=read(folder/"study.json")
    require(sha(apprentice.__file__)==receipt["grammar"]and sha(identify.__file__)==receipt["features"],
            "Review changed code before using these observations")
    result={}
    for k,item in receipt["files"].items():
        f=folder/(k+".npz")
        require(sha(f)==item["weights"],"Unexpected model")
        result[k]=apprentice.Forest(f)
    return result


def roles(names,request,model):
    require(1<=len(names)<=500 and 0<len(request.strip())<=4096,"Unsupported scope")
    choices=sorted(names,key=key)
    if len(choices)==1:return [dict(symbol=choices[0],score=None)],False
    full=" ".join(request.split())
    short=re.split(r"(?<=[.!?])\s",full)[0]
    labels=[re.sub(r"(?<=[a-z])([A-Z])",r"_\1",k).lower()for k in choices]
    x=np.array([phrase(k.strip("_").replace("_"," "))for k in labels])
    y=np.array([phrase(short),phrase(full)])
    votes=identify.rank(labels,[short,full],x,y,model)["learned"]
    scores=votes.mean(0)
    return [dict(symbol=choices[int(i)],score=float(scores[i]))for i in np.argsort(-scores,kind="stable")],bool(
            np.argmax(votes[0])!=np.argmax(votes[1]))


def verify(program,rows):
    lab.limits(program,"compute")
    calls=[[lab.literal(a)for a in x]for x,y in rows]
    (reply,),cost=lab.execute([program],"compute",calls,mode="exact",exact_types=True)
    require(key(reply.calls)==key(calls),"Wrong call")
    ok=len(reply.results)==len(rows)and all(v["ran"] and
          same(v["value"],lab.literal(y)) for v,(_,y)in zip(reply.results,rows))
    return dict(ok=ok,calls=len(rows),target=reply.source,evidence=key(reply.summary()),environment=cost["interpreter"] if isinstance(cost,dict)and "interpreter"in cost else key(cost))


def explore(project,request,bank,protected=()):
    defs=providers(project)
    candidates=[k for k in defs if not k.startswith(("_","test_"))]
    ranks,split=roles(candidates,request,bank["role"])
    name=ranks[0]["symbol"]
    record=dict(project=project.name,revision=project.revision,request=request,ranking=ranks[:5],disagreement=split,
                status="hold",authority=None,external_changes=0,model=PIN)
    def hold(reason):return dict(record,reason=reason)
    if len(defs[name])!=1:return hold("Multiple possible owners")
    path=defs[name][0]
    if path in protected:return hold("Protected file")
    record.update(subject=name,path=path)
    data=list(test_examples(project,{name},defs))
    if not data or any(r["owner"]!=path for _,_,_,r in data):return hold("Missing or ambiguous example owner")
    rows=list({key(xy):xy for _,x,y,_ in data for xy in [(x,y)]}.values())
    if not 2<=len(rows)<=128:return hold("Need 2 to 128 distinct observations")
    Situation(rows)
    record.update(observations=[r for _,_,_,r in data])
    if not all(len(x)<=4 for x,y in rows):return hold("At most four arguments")
    estimate=apprentice.predict(rows,bank["choice"])
    record.update(tried=estimate["used"],admitted=estimate["admitted"])
    if not estimate["learned"]:return hold("No supported program")
    checked=verify(estimate["learned"],rows)
    record.update(check=checked)
    if not checked["ok"]:return hold("Printed code failed independent replay")
    record.update(status="research preview",function=estimate["learned"],
           different_from_shortest=estimate["learned"]!=estimate["simple"],
           scope="Anonymous isolated function on the listed inputs only. The inferred role is unconfirmed. No patch.")
    return record


def main():
    parser=argparse.ArgumentParser(description="Review one possible role and its anonymous program. Never edits the project.")
    parser.add_argument("project")
    parser.add_argument("request")
    parser.add_argument("--protect",action="append",default=[])
    args=parser.parse_args()
    from pathlib import Path
    p=Project.scan(Path(args.project))
    require(set(args.protect)<=set(p.files),"Unknown protected path")
    result=explore(p,args.request,models(),args.protect)
    require(Project.scan(Path(args.project),p.name,p).revision==p.revision,"Project changed")
    print(json.dumps(result,indent=2))


if __name__=="__main__":
    try:main()
    except (ValueError,TypeError,SyntaxError,KeyError,OSError)as e:raise SystemExit("Stopped · "+str(e))
