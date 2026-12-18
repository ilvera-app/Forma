"""Falsification tests for the whole engineer, including useful success and induced failure."""
from __future__ import annotations

from collections import Counter
import dataclasses
import itertools
from pathlib import Path
import math
import os
import random
import sys
import tempfile
import time
import json

import numpy as np

from forma.agency import Character,TENDENCIES,Experience
from forma.history import History,condition,Conflict,Missing,EVENT,CURRENT,STAGES
from forma.project import Project
from forma.engine import Engineer,Settings
from forma.walkthrough import EXAMPLE,BRIEF,NAMES,example
from forma.life import rethink,episode
from forma.paths import HOME,STATE,MODELS,require,key,digest,read,sha,save,component_name,canonical
from forma.review import Artifact,compare
from forma.concepts import Term,kind,execute,arg,literal,same,Outside,INT,BOOL
from forma.world import Scene
from forma.targets import finite,Unit,guest
from forma.reason import grid,distinguish
from forma.mind import Mind
from forma.taste import Panel
from .retest import sources


def deny(fn,errors=(Conflict,Missing,ValueError)):
    try:
        fn()
    except errors:
        return
    raise AssertionError("Blocked operation proceeded")


def gates():
    cases=Counter()
    for observations in itertools.product(("absent","yes","no","both"),repeat=5):
        for signs in [(True,)*5,(True,False,True,False,False)]:
            claims=[]
            expected=[]
            for j,(choice,sign)in enumerate(zip(observations,signs)):
                name=f"need {j}"
                if choice in ("yes","both"):
                    claims.extend([(name,True,"build",["observed",j,True])]*3)
                if choice in ("no","both"):
                    claims.append((name,False,"second",["observed",j,False]))
                expected.append({"absent":"unknown","both":"conflict","yes":"yes" if sign else "no",
                                 "no":"no" if sign else "yes"}[choice])
            decision=condition("branch",[(f"need {i}",s) for i,s in enumerate(signs)],claims)
            require(decision["satisfied"]==all(x=="yes"for x in expected),"Bad support")
            require([r["state"]for r in decision["requirements"]]==expected,"Omitted witness")
            cases[decision["satisfaction"]]+=1
    s=Scene("working","test","revision","m")
    node=s.relate("file","source",dict(hash=key("contents")))
    first=s.relate("proposal","hypothesis",dict(ok=True),{"file":node})
    later=s.relate("proposal","hypothesis",dict(ok=False),{"file":node})
    s.matter(first,[("test",True)])
    s.matter(later,[("test",True)])
    s.relate("acceptable","simulation",dict(state=True),dict(candidate=later))
    evidence=s.measure(first,"test",True,"independent",dict(outcome=True))
    require(s.assess(first)["satisfied"] and not s.assess(later)["satisfied"],"Imaginary became true")
    deny(lambda:s.relate("offer","simulation",dict(nested=[dict(permission=1)])))
    s.receipts[later].append(evidence)
    deny(lambda:s.assess(later))
    s.receipts[later].clear()
    snap=s.publish()
    require(len(s.dependencies(node))==len(s.nodes),"Claims lost in invalidation")
    snap["nodes"][first]["detail"]["ok"]=False
    deny(lambda:Scene.verify(snap))
    return dict(decisions=dict(cases),total=sum(cases.values()),false_grants=0)


def memory(folder):
    f=folder/"interrupt.sqlite"
    decisions=[]
    with History(f)as h:
        h.begin("a","rev","request","m",dict(protected=["q"]),10)
        initial=h.tip
        deny(lambda:h.step(None,"observe",{}))
        deny(lambda:h.step(h.tip,"decide",{}))
        deny(lambda:h.step(h.tip,"observe",{"permission":True}))
        deny(lambda:h.step(h.tip,"observe",{},memory={"episodes":[]}))
        require(h.tip==initial,"Invalid attempt changed history")
    with History(f)as h:
        deny(lambda:h.begin("a","rev","q","m",{},1))
        h.recover()
        require(h.current is None,"Unfinished first attempt was treated as complete")
        h.begin("a","rev","q","m",{"version":1},2)
        for i,k in enumerate(("observe","interpret","focus","imagine","check","decide","remember","reflect","finish")):
            h.step(h.tip,k,dict(index=i),memory={"signals":{"old":True}}if k=="remember"else None)
        base=h.tip
    stages=["observe","interpret","focus","imagine","check","imagine","check","decide","render",
            "remember","reflect","dream","practice","judge"]
    for i in range(len(stages)+1):
        with History(f)as h:
            h.begin("a","after","q","m",{"version":2},3)
            for s in stages[:i]:
                h.step(h.tip,s,dict(stage=s),memory={"signals":{"old":False}}if s=="remember"else None)
            incomplete=h.tip
        with History(f)as h:
            deny(lambda:h.rollback(incomplete))
            h.recover()
            require(h.current["phase"]=="finish"and h.recall("a","signals")=={"old":True},"Incomplete recovery")
            decisions.append(h.tip)
    with History(f)as a,History(f)as b:
        a.begin("a","after","question 1","m",{},2)
        deny(lambda:b.begin("a","after","question 2","m",{},2))
    with History(f)as h:
        h.recover()
        h.rollback(base)
        report=h.audit()
        require(report["counts"]["restore"]==len(decisions)+3,"Restoration count")
    return dict(recovered=len(decisions),depth=report["depth"],writes_after_stale_commit=0)


def signal_paths():
    c=Character()
    before=c.memory()
    c.feel(Experience(.92,.9,.95,.9,.96,0,None,1.,.92))
    c.feel(Experience(.75,.2,.4,.55,.31,1,.85,0.,.9))
    after=c.memory()
    baseline=c.control()
    effects={}
    for channel in TENDENCIES:
        alternate=Character(after,muted=[channel]).control()
        modified=[k for k in baseline if abs(baseline[k]-alternate[k])>1.e-7]
        require(modified,"Inert signal "+channel)
        effects[channel]=modified
    require(all(before["disposition"][k]!=after["disposition"][k]for k in TENDENCIES),"Fixed personality")
    return dict(states=[before,after],controls=baseline,changed=effects,claim="causal connection only")


def models():
    brain=Mind()
    rng=np.random.default_rng(59)
    from forma.mind import KINDS
    errors=[]
    trials=0
    for _ in range(32):
        for q in KINDS:
            n=int(rng.integers(2,81))
            x=rng.normal(size=(n,176)).astype("f")
            i=rng.permutation(n)
            expected=brain.read(q,x).logits[i]
            rows=brain.read(q,x[i]).logits
            errors.append(float(np.max(abs(expected-rows))))
            trials+=len(i)
    deny(lambda:brain.read("locate",[[math.nan]]))
    deny(lambda:brain.read("prefer",np.zeros((2,177))))
    deny(lambda:brain.read("missing",[[0.]]))
    require(max(errors)<1.e-4,"Order changed numerical decisions")
    return dict(cases=len(errors),rows=trials,maximum=max(errors))


def circuits():
    """Random composed integer and Boolean expressions, including branching and target type."""
    rng=random.Random(9217)
    a,b=arg(0),arg(1)
    def expression(depth,truth=False):
        if depth==0:
            return Term("below",(a,b)) if truth else rng.choice([a,b,literal(-2),literal(0),literal(3)])
        op=rng.choice(["equal","different","at_least","above","at_most","below","both","either","invert"]
                       if truth else ["choose","combine","product","difference","smaller","larger","negate","magnitude"])
        sub=lambda truth=False:expression(depth-1,truth)
        if op=="choose":
            return Term(op,(sub(True),sub(),sub()))
        if op in ("magnitude","negate","invert"):
            return Term(op,(sub(op=="invert"),))
        return Term(op,(sub(op in ("both","either")),sub(op in ("both","either"))))
    domain=grid([INT,INT],3)
    units=[]
    programs=set()
    counts=Counter()
    fuel=0
    while len(units)<100:
        t=expression(rng.randint(1,3),bool(rng.randrange(2)))
        if t.identity in programs:
            continue
        programs.add(t.identity)
        u=Unit("compute",("left","right"),t,domain)
        result,evidence=finite(u)
        require(evidence["equivalent"],"Binary target diverged")
        counts.update(n.name for n in t.parts())
        fuel+=evidence["fuel"]
        units.append(u)
    checks=0
    for i in range(0,len(units),10):
        part=units[i:i+10]
        rows,proof=guest().evaluate(part)
        require(proof["state"]=="ran","Missing guest evidence")
        for u,actual in zip(part,rows,strict=True):
            expected=execute(u.term,domain)
            require(actual is not None and all(same(x,y)for x,y in zip(actual,expected,strict=True)),"Bad executable")
            checks+=len(actual)
    deny(lambda:finite(Unit("over",("a",),Term("product",(a,a)),[[2**32]])))
    deny(lambda:finite(Unit("over",("a",),Term("negate",(a,)),[[-2**63]])))
    deny(lambda:finite(Unit("over",("a",),a,[[1],[False]])))
    deny(lambda:Term.read(["literal",[]]))
    deny(lambda:Term.read(["input",-1]))
    deny(lambda:Term.read(["unknown",["input",0]]))
    identity=distinguish(Term("product",(a,literal(1))),a,[INT])
    counter=distinguish(Term("combine",(a,literal(1))),a,[INT])
    require(identity["result"]=="equivalent within bound" and counter["result"]=="distinct","Equivalence proof")
    return dict(programs=len(units),rows=checks,operations=dict(counts),fuel=fuel,
                compared=["pure expressions","emitted Python in WASI","WebAssembly integer kernel"])

def replay(folder):
    engineer=Engineer()
    config=Settings(language="off",dream_steps=2)
    src=Project.scan(EXAMPLE,"Ferry")
    trials=[]
    decisions=[]
    for i,parallel in enumerate((1,1,3)):
        f=folder/f"replay{i}.sqlite"
        with History(f)as h:
            view=example(engineer,h,dataclasses.replace(config,parallel=parallel))
            d=view.brief
            require(d["decision"]["status"]=="checked preview","No functional preview")
            require(d["decision"]["chosen"]["effects"]["after"]["passed"]==10,"Lost assertions")
            require(len(view.files["proposal.patch"])>0,"Empty change")
            selected=d["decision"]["chosen"]
            require(len(selected["targets"])==2 and all(r["wasm"]["equivalent"] for r in d["targets"]),
                   "Missing realization")
            graph=json.loads(view.files["world.json"])
            Scene.verify(graph)
            for name,digest0 in d["artifacts"].items():
                require(digest(view.files[name])==digest0==digest(h.read_blob(digest0)),"Lost evidence")
            trials.append(dict(head=h.tip,ms=view.times["total"],parallel=parallel,checks=d["totals"]))
            decisions.append([t["id"]for t in selected["targets"]])
        with History(f)as h:
            h.audit()
            require(all(h.read_blob(v).decode()==src.source(k) for k,v in src.manifest.items()),"Lost source")
            require(h.tip==trials[-1]["head"],"Restart changed memory")
    require(trials[0]["head"]==trials[1]["head"],"Repeat history changed")
    require(decisions[0]==decisions[2],"Concurrent choice differs")
    require(Project.scan(EXAMPLE,"Ferry").revision==src.revision,"Source changed")
    with History(folder/"replay2.sqlite")as h:
        start=h.tip
        thought=rethink(h,src,engineer,5)
        require(not thought.brief["decision"]["live_write"],"Reflection wrote a project")
        require(all(a["measured"]is None for a in thought.brief["dreams"]),"Dream turned real")
        h.rollback(start)
        second=example(engineer,h,config)
        require(second.brief["totals"]["history"]==2,"Earlier project lost")
        h.rollback(start)
        require(len(h.recall(src.name,"episodes"))==1,"Prior view missing")
        stale=engineer.live(h,src,BRIEF,config,names=NAMES,protected=("ferry/invoice.py",),
                             rescan=lambda:Project.from_text(src.name,{"other.py":"def other(): pass"}))
        require(stale.brief["decision"]["chosen"]is None and "proposal.patch"not in stale.files,
                "Stale work escaped")
        h.rollback(start)
        limited=engineer.live(h,src,BRIEF,dataclasses.replace(config,deadline_ms=1),names=NAMES)
        require("proposal.patch"not in limited.files,"Expired work escaped")
        h.rollback(start)
        conflicting=engineer.live(h,src,"Fix billable\nassert billable(2, 8) == 7",config)
        require("proposal.patch"not in conflicting.files,"Contradiction lost")
        h.rollback(start)
        banned=engineer.live(h,src,"Fix charge",config,protected=("ferry/fees.py",))
        require("proposal.patch"not in banned.files,"Protected path changed")
        h.rollback(start)
        override=engineer.live(h,src,"Fix charge",config,direction={"charge":"unknown"})
        require("proposal.patch"not in override.files,"Missing directed option silently replaced")
        h.audit()
    return dict(trials=trials,stable=True,stale_rejected=True,thoughts=thought.brief["counts"],
                hold_stress=["stale","deadline","conflict","protected","unavailable user choice"])


def changes(folder):
    start=time.perf_counter()
    files={f"m{i}.py":f"from m{i-1} import x{i-1}\ndef x{i}(n): return x{i-1}(n)+1\n"for i in range(1,80)}
    files["m0.py"]="def x0(n): return n+1\n"
    files.update({f"unrelated/{i}.js":f"export const v{i} = {i};\n"for i in range(120)})
    root=folder/"map"
    (root/"unrelated").mkdir(parents=True)
    for k,v in files.items():
        (root/k).write_bytes(v.encode())
    (root/".env").write_text("excluded marker")
    p=Project.scan(root,"change")
    require(".env"not in p.files and ".env"in p.omitted,"Excluded file was read")
    require(len(p.close(["m0.py"]))==80,"Initial dependency missing")
    table=[]
    rng=random.Random(582)
    for _ in range(80):
        j=rng.randrange(80)
        path=f"m{j}.py"
        files[path]+="\n# evolved\n"
        (root/path).write_bytes(files[path].encode())
        a=time.perf_counter()
        q=Project.scan(root,"change",p)
        b=time.perf_counter()
        fresh=Project.scan(root,"change")
        c=time.perf_counter()
        require(fresh.index()==q.index(),"Source reconstruction changed")
        delta=q.change(p.index())
        require(set(delta["affected"])=={f"m{k}.py"for k in range(j,80)},"Stale dependency")
        require(delta["changed"]==[path],"Wrong changed input")
        deny(lambda:q.imagine(p.revision,[(path,None,files[path])]))
        table.append([len(delta["affected"]),1000*(b-a),1000*(c-b)])
        p=q
    for target in ["../secret.py","/tmp/thing","a/../b.py","a\\b.py","c:/data","a//b.py",".env"]:
        deny(lambda:p.imagine(p.revision,[(target,None,"content")]))
    return dict(revisions=len(table),files=len(files),affected=sum(row[0]for row in table),
             timing=np.percentile(np.array(table)[:,1:],[50,95],axis=0).tolist(),
             forecast="warm parse reuse and full reconstruction",seconds=time.perf_counter()-start)


def identity(folder):
    from forma.taste_data import ratings,comparisons
    styles,values,categories,groups,side,(a,b,c),info=ratings("code")
    from code_people import ZIP
    import zipfile
    with zipfile.ZipFile(ZIP)as z:
        locations=[name for k in ("java","cuda","python")for name in
             sorted((n for n in z.namelist()if n.startswith(f"dataset/snippets/{k}/")and n.endswith(".jsnp")),
                    key=lambda n:int(Path(n).stem))]
        i,left,right,y=next(t for t in comparisons(values,categories,groups,side==0,c,6,749) if t[-1]!=0)
        items=[Artifact("snippet",z.read(locations[u]).decode("utf8","replace").encode())for u in (left,right)]
    feedback=dict(reply="first"if y==1 else "second",producer="historical readability study",
                  receipt=key([sha(ZIP),i,left,right]))
    project="review"
    brief="Which snippet reads more clearly?"
    with History(folder/"people.sqlite")as h:
        before=compare(h,project,"code",brief,items,person="reader")
        initial=before.brief["decision"]["own"]
        override=compare(h,project,"code",brief,items,person="reader",direction=1-initial)
        d=override.brief["decision"]
        require(d["disagree"] and d["own"]==initial and d["selected"]==1-initial,"Lost direction")
        require(h.recall(project,"preferences")=={},"Temporary instruction leaked")
        observed=compare(h,project,"code",brief,items,person="reader",observation=feedback)
        require(observed.brief["feedback"]["updated"],"Feedback lost")
        checkpoint=h.tip
        for space,user in [("elsewhere","reader"),(project,"someone")]:
            new=compare(h,space,"code",brief,items,person=user)
            require(new.brief["assessment"]["history"]==0 and new.brief["decision"]["direction"]is None,
                    "Unrelated person inherited history")
    with History(folder/"people.sqlite")as h:
        after=compare(h,project,"code",brief,items,person="reader")
        require(after.brief["assessment"]["history"]==1,"Personal memory lost")
        failed=[items[0],Artifact("broken",items[1].raw,dict(within_bounds=False))]
        blocked=compare(h,project,"code",brief,failed,person="reader",direction=1)
        require(blocked.brief["decision"]["held"],"Technical failure was overridden")
        h.rollback(before.brief["checkpoint"])
        require(h.recall(project,"preferences")=={},"Undo failed")
        h.audit()
    return dict(override_expires=True,individual=True,feedback=feedback["receipt"],restart=True,reverted=True,
                hard_checks_survive=True)


if __name__=="__main__":
    name=component_name(sys.argv[1])
    functions=[gates,memory,signal_paths,models,circuits,replay,changes,identity]
    if len(sys.argv)>2:
        functions=[f for f in functions if f.__name__ in sys.argv[2:]]
    record=dict(code=sources(),harness=sha(__file__),checks={})
    f=HOME/"results"/name/"assurance.json"
    with tempfile.TemporaryDirectory(dir=STATE)as t:
        for fn in functions:
            start=time.perf_counter()
            try:
                reply=fn()if not fn.__code__.co_argcount else fn(Path(t))
                result=dict(ok=True,detail=reply)
            except Exception as err:
                import traceback
                result=dict(ok=False,issue=str(err)[:300],trace=traceback.format_exc()[-800:])
            result.update(seconds=time.perf_counter()-start)
            print(fn.__name__,result["ok"],round(result["seconds"],2),result.get("issue",""),flush=True)
            record["checks"][fn.__name__]=result
            save(f,record)
    require(record["code"]==sources(),"Changed system under test")
    if any(not v["ok"]for v in record["checks"].values()):
        sys.exit(1)
