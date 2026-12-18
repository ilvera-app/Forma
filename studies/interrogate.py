"""Frozen decisions with and without acquisition. Fresh held calls live in another process."""
from __future__ import annotations

from collections import Counter
import sys
import time
import json
import ast
import numpy as np

from forma.engine import Engineer,Settings
from forma.history import History
from forma.project import Project
from forma.targets import Unit,guest
from forma.concepts import Term,kind,same,execute
from forma.intent import Goal,public_examples
from forma.paths import STATE,HOME,MODELS,read,sha,key,save,seal,require,canonical
from forma.probe import Interface,choose_inputs,incorporate
from forma.deliberate import imagine,register
from forma.world import Scene
from forma.transfer import phrase
from forma.requirements import obligations,read_limits
from .interface_data import POOL,PROTOCOL
from .retest import sources


POLICIES=["none","ordered","random","diverse","contrast"]
REPORT=HOME/"results/inquiry"


def profile():
    return dict(model=sources(),code=sha(__file__),contract=sha(PROTOCOL),dataset=sha(POOL/"manifest.json"))


def opened():
    m=read(POOL/"manifest.json")
    for f,k in [("public.json","public"),("observed.json","observations")]:
        require(m["files"][k]==sha(POOL/f),"Changed interface")
    return read(POOL/"public.json"),read(POOL/"observed.json")


def wording(item):
    # Keep the problem statement. Strip examples and standalone expected output lines.
    kept=[]
    for line in item["brief"].splitlines():
        content=line.strip()
        if not content or any(mark in line for mark in ("==","=>"," -> ","assert ",">>>")) or len(line)>500:
            continue
        if not any(t.isalpha()for t in content):
            continue
        try:
            ast.literal_eval(content)
            continue
        except (ValueError,SyntaxError,RecursionError):
            pass
        kept.append(content)
    return " ".join(kept)[:620]or"Reproduce the observed behavior."


def oracle(t,records):
    r=records[t["identity"]]
    return Interface(t["identity"],t["available"],r["values"],r["record"])


def goal(item):
    params=tuple(f"x{i}"for i in range(len(item["inputs"][0][0])))
    return Goal(item["name"],"proposed/"+item["name"]+".py",params,item["inputs"],
                [dict(kind="recorded public outcome",owner=item["source"])]*2,assisted=True)


def control(t,observations,agent):
    g=goal(t)
    prompt=wording(t)
    view=phrase(prompt)
    readings=read_limits(prompt)
    conditions=obligations(readings)
    start=time.perf_counter()
    board=imagine(g,agent.mind,agent.library,None,prompt,view,dict(attempts=320,
                  exploration=.5,verify=.5,innovation=.35),"new",agent.panel,None,[],
                  maximum=12,readings=readings,requirements=conditions)
    scene=Scene("acquire",t["identity"],g.identity,agent.mind.identity)
    request=scene.relate("brief","source",dict(statement=prompt))
    register(scene,request,board)
    choices=[v.term for v in board.options]
    preferences=[v.utility for v in board.options]
    summary=dict(id=t["identity"],inputs=key(t["inputs"]),candidates=len(choices),
            steps=board.search.evaluated,exposure=key(t["available"]),methods={})
    for mode in POLICIES:
        reader=oracle(t,observations)
        diary=choose_inputs(choices,preferences,g.examples,reader,
                   0 if mode=="none"else 2,method=mode if mode!="none"else "ordered",
                   seed=int(key([t["identity"],"check"])[:8],16))
        live,_=incorporate(board,diary,reader.origin)
        kept=live.options[0] if live.options else None
        summary["methods"][mode]=dict(record=diary,removed=len(choices)-len(live.options),
                 term=kept.term.code if kept else None,program=kept.program if kept else None)
    summary["ms"]=1000*(time.perf_counter()-start)
    return summary


def whole(t,observations,agent):
    g=goal(t)
    prompt=wording(t)
    p=Project.from_text(t["identity"],{"README.md":prompt})
    ident=t["identity"].split("/")[-1]
    src=POOL/"runs"/f"{ident}.sqlite"
    config=Settings(budget=320,new=True,inquiries=2,alternatives=12,dream_steps=1)
    reader=oracle(t,observations)
    with History(src)as h:
        h.recover()
        require(h.current is None,"Finished instance")
        output=agent.live(h,p,prompt,config,supplied=[dict(name=g.name,parameters=g.names,examples=g.examples)],
                instruments={g.name:reader},person="public")
        proposal=output.brief["decision"]["chosen"]
        candidate=proposal["targets"][0]if proposal else None
        audit=h.audit()
        require(output.brief["totals"]["evaluated"]<=320,"Unbounded replan")
        selected=dict(record=output.brief["inquiries"].get(g.name,[]),removed=output.brief["totals"]["refutations"],
                 term=candidate["relation"]if candidate else None,program=candidate["program"]if candidate else None)
        return dict(id=t["identity"],inputs=key(t["inputs"]),methods=dict(whole=selected),
                    steps=output.brief["totals"]["evaluated"],status=output.brief["decision"]["status"],
                    lineage=audit["head"],ms=output.times["total"])


def predict(mode):
    rows,observations=opened()
    policy=profile()
    seal(REPORT/"assignment.json",policy)
    agent=Engineer()
    responses=[]
    began=time.monotonic()
    for i,item in enumerate(rows):
        single=POOL/mode/(item["identity"].split("/")[-1]+".json")
        if single.exists():
            r=read(single)
            require(r["pin"]==key(policy),"Changed version")
        else:
            try:
                r=(control if mode=="comparisons"else whole)(item,observations,agent)
            except Exception as error:
                import traceback
                r=dict(id=item["identity"],failure=type(error).__name__,reason=str(error)[:300],
                       details=traceback.format_exc()[-670:],methods={})
            r["pin"]=key(policy)
            save(single,r)
        responses.append(r)
        if (i+1)%25==0:
            print(mode,i+1,round(time.monotonic()-began,1),Counter(r.get("failure")for r in responses),flush=True)
    require(profile()==policy,"Policy changed")
    path=POOL/f"plans-{mode}.json"
    save(path,responses)
    seal(REPORT/f"submission-{mode}.json",dict(forecasts=sha(path),policy=key(policy)))
    print("sealed",mode,len(responses),flush=True)

def grade():
    policy=read(REPORT/"assignment.json")
    require(profile()==policy,"Different implementation")
    releases={}
    for mode in ("comparisons","whole"):
        asset=POOL/f"plans-{mode}.json"
        pin=read(REPORT/f"submission-{mode}.json")
        require(pin["forecasts"]==sha(asset)and pin["policy"]==key(policy),"Submission mismatch")
        releases[mode]=read(asset)
    manifest=read(POOL/"manifest.json")
    require(manifest["files"]["later"]==sha(POOL/"reserved"/"later.json"),"Changed holdout")
    visible,access=opened()
    later=read(POOL/"reserved"/"later.json")
    details=[]
    jobs={}
    for item,line,runtime in zip(visible,releases["comparisons"],releases["whole"],strict=True):
        ident=item["identity"]
        require(ident==line["id"]==runtime["id"],"Missing row")
        final=later[ident]
        forbidden={key(row)for row,y in final}
        require(not forbidden&{key(a)for a in item["available"]+[r for r,y in item["inputs"]]},"Leaked input")
        row=dict(id=ident,checks=len(final),errors=[],methods={})
        for r in (line,runtime):
            if "failure"in r:
                row["errors"].append(r["failure"])
        methods={**line["methods"],**runtime["methods"]}
        for k in [*POLICIES,"whole"]:
            out=methods.get(k,{})
            record=out.get("record",[])
            require(len(record)<=(0 if k=="none"else 2),"Over budget")
            seen=oracle(item,access)
            for pair in record:
                q=pair["question"]
                require(q["call"]==item["available"][q["index"]] and key(q)==pair["commitment"] and
                    seen.observe(q["index"]).summary()==pair["receipt"],"Missing real measurement")
            entry=dict(offered=bool(out.get("term")),removed=out.get("removed",0),queries=len(record),
                       solved=False,executed=False,correct_cases=0)
            if out.get("term"):
                goal0=goal(item)
                u=Unit(goal0.name,goal0.names,Term.read(out["term"]),[a for a,y in final])
                require(u.text()==out["program"],"Published implementation changed")
                jobs[u.receipt()]=u
                entry["submission"]=u.receipt()
            row["methods"][k]=entry
        details.append(row)
    outcomes={}
    def check(keys):
        try:
            values,evidence=guest().evaluate([jobs[k]for k in keys])
        except (ValueError,TypeError):
            evidence=dict(state="batch failure")
            values=[None]*len(keys)
        if evidence["state"]!="ran" and len(keys)>1:
            check(keys[:len(keys)//2])
            check(keys[len(keys)//2:])
        else:
            outcomes.update(zip(keys,values))
    ids=list(jobs)
    for i in range(0,len(ids),6):
        check(ids[i:i+6])
    summary={}
    for name in [*POLICIES,"whole"]:
        scores=[]
        for row in details:
            p=row["methods"][name]
            if p["offered"]:
                measured=outcomes[p["submission"]]
                if measured is not None:
                    cases=later[row["id"]]
                    correct=[same(v,y)for v,(_,y)in zip(measured,cases,strict=True)]
                    p.update(executed=True,correct_cases=sum(correct),solved=all(correct))
            scores.append(p)
        metrics={k:sum(r[k]for r in scores)for k in ("offered","solved","executed","correct_cases","queries","removed")}
        metrics.update(false=metrics["offered"]-metrics["solved"],missing=len(scores)-metrics["offered"])
        summary[name]=metrics
        print(name,metrics,flush=True)
    stats=dict(counts=manifest["sizes"],scores=summary,rows=details,inputs=key(policy),
               errors=dict(Counter(problem for row in details for problem in row["errors"])),
               times={k:np.percentile([v["ms"]for v in rows if "ms"in v],[50,95]).tolist()for k,rows in releases.items()})
    save(REPORT/"results.json",stats)


if __name__=="__main__":
    for job in sys.argv[1:]:
        if job=="grade":
            grade()
        else:
            predict(job)
