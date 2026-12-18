"""Find simultaneous missing behaviors from independently observed callers."""
from __future__ import annotations

from collections import Counter
import itertools,random,time,sys,ast
import numpy as np

from forma import inversion,lab
from forma.partner import reconstruct,offer
from forma.concepts import Term,execute,same
from forma.engine import Engineer,Settings
from forma.history import History,version
from forma.project import Project
from forma.paths import HOME,STATE,seal,sha,key,require,component_name,read,canonical,digest
from forma.linked import link

PROTOCOL=HOME/"studies/INVERSE.md"
PROBLEMS=24
TRAIN=((1,7),(0,3),(8,2),(4,4),(12,5),(3,0),(2,9),(3,5),(9,2),(7,6))
EFFECTS=(lambda a,b:a+b,lambda a,b:a*b,lambda a,b:a-b,lambda a,b:b-a, min,max,
         lambda a,b:a+b+1,lambda a,b:max(0,a-b))
NAMES=("cedar","birch","maple","river","vale","orchard","cove","elm","reef","fir","oak","pine")


def make(j):
    seed=random.Random(921781+j)
    n=2+j%2
    roles=seed.sample(NAMES,n)
    methods=seed.sample(range(len(EFFECTS)),n)
    tests=list(TRAIN)
    seed.shuffle(tests)
    files={"work/__init__.py":""}
    owner={}
    for i,name in enumerate(roles):
        dest=f"work/site{i}.py"
        files[dest]=f"def {name}(x: int, y: int) -> int:\n    return 0\n"
        owner[name]=dest
    callers=[]
    body="".join(f"from work.site{i} import {name}\n"for i,name in enumerate(roles))
    values=""
    for z,coefficient in enumerate(seed.sample([-4,-3,-2,-1,1,2,3,4],n)):
        label=f"account_{z}"
        callers.append(label)
        weights=[coefficient**k for k in range(n)]
        shift=seed.randint(-9,9)
        args=[f"{w} * {role}(x, y)"for role,w in zip(roles,weights)]
        seed.shuffle(args)
        body+="\n\ndef "+label+"(x, y):\n    return "+" + ".join(args)+f" + {shift}\n"
        values+="\n\ndef test_"+label+"():\n"
        for a,b in tests:
            y=shift+sum(w*EFFECTS[k](a,b)for k,w in zip(methods,weights))
            values+=f"    assert {label}({a}, {b}) == {y}\n"
    files["work/accounts.py"]=body
    files["tests/test_accounts.py"]="from work.accounts import "+", ".join(callers)+"\n"+values
    prompt="Fix "+", ".join(roles[:-1])+" and "+roles[-1]+"."
    public=dict(name="ledger"+str(j),request=prompt,files=files,protected=sorted(set(files)-set(owner.values())))
    private=dict(effects=dict(zip(roles,methods)),addresses=owner,rows=tests,callers=callers)
    return public,private


def signature():
    return dict(model=version()["local"],script=sha(__file__),contract=sha(PROTOCOL),
                n=PROBLEMS,inputs=key([key(make(j)[0])for j in range(PROBLEMS)]),budget=420)


def setup(label):
    output=HOME/"results/inverse"/component_name(label)
    print(seal(output/"frozen.json",signature()),flush=True)


def open_run(label):
    output=HOME/"results/inverse"/component_name(label)
    require(read(output/"frozen.json")==signature(),"Revision mismatch")
    return output,sha(output/"frozen.json")


def decide(engine,j,task,mode,folder):
    p=Project.from_text(task["name"],task["files"])
    start=time.monotonic()
    with History.workspace(folder/"history.sqlite",separate=True)as h:
        settings=Settings(budget=420,from_callers=mode=="inference")
        try:
            r=engine.pursue(h,p,task["request"],settings,protected=task["protected"])
            info=h.confirm(r)
            choice=r.brief["decision"]
            result=dict(about=r.brief.get("derived"),status=choice["status"],decision=info,
                     changes=choice["external_changes"],attempts=len(r.brief["attempts"]),
                     offered=bool(offer(r)),hidden_disputes=len(r.brief.get("alternatives",[])),
                     program=None,trace=None)
            require(not choice["external_changes"]and not choice["authorization"],"Wrong authority")
            if offer(r):
                branch=reconstruct(p,r,task["protected"])
                result.update(program={t["name"]:t["relation"] for t in offer(r)["targets"]},
                          touched={path:branch.source(path)for path in branch.files
                                   if branch.manifest[path]!=p.manifest.get(path)},
                          trace=r.brief["review"]["fresh"])
            r.export(folder/"report")
            result["summary"]=sha(folder/"report/summary.json")
            h.audit()
        except Exception as e:
            result=dict(status="error",offered=False,error=type(e).__name__+": "+str(e)[:256])
            h.recover()
    result["seconds"]=time.monotonic()-start
    return result


def predict(label,worker):
    output,pin=open_run(label)
    agent=Engineer()
    source=STATE/"inverse"/label
    for j in range(worker,PROBLEMS,4):
        task,_=make(j)
        modes=["direct","inference"]
        if j%3==0:modes.reverse()
        for m in modes:
            dst=source/str(j)/m
            if (dst/"attempt.json").exists():
                require(read(dst/"attempt.json")["settings"]==pin,"Old record")
                continue
            data=decide(agent,j,task,m,dst)
            print(worker,j,m,data["status"],round(data["seconds"],2),data.get("error",""),flush=True)
            seal(dst/"attempt.json",dict(settings=pin,question=key(task),result=data))
    require(open_run(label)[1]==pin,"Engine changed")


def commit(label):
    folder,pin=open_run(label)
    records=[]
    for j in range(PROBLEMS):
        t,_=make(j)
        for m in ["direct","inference"]:
            dest=STATE/"inverse"/label/str(j)/m
            f=dest/"attempt.json"
            item=read(f)
            require(item["settings"]==pin and item["question"]==key(t),"Not that task")
            data=item["result"]
            if not data.get("error"):
                require(sha(dest/"report/summary.json")==data["summary"] and
                      all(sha(dest/"report"/k)==v for k,v in data["decision"]["artifacts"].items()),"Unbound decision")
            records.append(dict(j=j,mode=m,attempt=sha(f)))
    return seal(folder/"proposals.json",dict(pin=pin,decisions=records))


def grade(label):
    output,pin=open_run(label)
    frozen=read(output/"proposals.json")
    require(pin==frozen["pin"]and sha(output/"proposals.json")==commit(label),"Bad commitment")
    results={}
    records=[]
    for desc in frozen["decisions"]:
        j,m=desc["j"],desc["mode"]
        task,private=make(j)
        folder=STATE/"inverse"/label/str(j)/m
        attempt=read(folder/"attempt.json")["result"]
        item=dict(j=j,mode=m,offered=attempt["offered"],status=attempt["status"],
                  problem=attempt.get("error"),seconds=attempt["seconds"],rows=0,
                  positive=False,signed=False,disagreements=attempt.get("hidden_disputes",0),proofs=0)
        expected=private["effects"]
        item["wanted"]=len(expected)*len(private["rows"])
        if attempt.get("about"):
            system=read(folder/"report/requirements.json")
            item["proofs"]=inversion.verify(system)
            for s in system["forced"]:
                v=system["calls"][s["index"]]
                fn=expected[v["name"]]
                require(v["owner"]==private["addresses"][v["name"]]and s["answer"]==EFFECTS[fn](*v["arguments"]),
                           "Unjustified helper answer")
        if attempt["offered"]:
            check=read(folder/"report/recheck.json")
            require(check["outer"]["confirmed"]and check["all_passed"],"Unconfirmed claim")
            require(set(attempt["program"])==set(expected),"Scope mismatch")
            dst=Project.from_text(task["name"],{**task["files"],**attempt["touched"]})
            inputs=[[a,b]for a,b in itertools.product(range(-7,8),repeat=2)]
            signs=[a>=0 and b>=0 for a,b in inputs]
            trials=[]
            for name,body in attempt["program"].items():
                focus=link(dst,private["addresses"][name],name)
                (actual,),charge=lab.execute([focus.source],name,inputs,mode="exact")
                expect=[EFFECTS[expected[name]](*x)for x in inputs]
                observed=[r["ran"]and same(r["value"],v)for r,v in zip(actual.results,expect)]
                live=execute(Term.read(body),inputs)
                agree=bool(live)and len(actual.results)==len(inputs)and all(
                           v["ran"]and same(x,v["value"]) for x,v in zip(live,actual.results,strict=True))
                correct=agree and all(observed)
                regular=agree and all(q for allowed,q in zip(signs,observed)if allowed)
                trials.append(dict(name=name,seen=charge,regular=regular,all=correct,
                              matched=sum(observed),agrees=agree,reading=key(actual.summary())))
            item.update(positive=all(v["regular"]for v in trials),signed=all(v["all"]for v in trials),
                        trials=trials,rows=len(inputs)*len(expected))
        records.append(item)
    for m in ["direct","inference"]:
        r=[v for v in records if v["mode"]==m]
        counts={k:sum(v[k]for v in r)for k in ("offered","positive","signed","wanted","proofs","rows","disagreements")}
        timings=np.percentile([v["seconds"]for v in r],[50,95]).tolist()
        results[m]=dict(n=len(r),seconds=timings,states=Counter(v["status"]for v in r),**counts)
        print(m,results[m],flush=True)
    print(seal(output/"results.json",dict(pin=sha(output/"proposals.json"),outcome=results,records=records)))


if __name__=="__main__":
    action,label=sys.argv[1:3]
    if action=="predict":predict(label,int(sys.argv[3]))
    else:{"setup":setup,"commit":commit,"grade":grade}[action](label)
