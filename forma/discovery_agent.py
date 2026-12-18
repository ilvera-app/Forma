"""An opt-in read-only project preview with scoped, evidence-backed experience."""
from pathlib import Path
import argparse,json
from .paths import HOME,STATE,read,sha,key,require,seal
from . import discover as d,experience_ops as experience,discovery_risk,intent_bridge
from .compiled_discovery import Engine
from .focus_trial import locate
from .intent import providers,test_examples
from .project import Project
from .tryout import verify

WEIGHTS=STATE/"discovery"
RECEIPTS=HOME/"results/discovery"

def archive():
    pin=read(RECEIPTS/"experience.json")
    require(pin["library"]==sha(WEIGHTS/"expanded.json")and pin["engine"]==sha(experience.__file__),"Knowledge drift")
    require(sha(d.__file__)==read(RECEIPTS/"library.json")["engine"],"Primitive drift")
    return read(WEIGHTS/"expanded.json")

def records(project,name,defs):
    if len(defs[name])!=1:return []
    examples=[];seen={}
    for _,x,y,r in test_examples(project,{name},defs):
        if r["owner"]!=defs[name][0]:return []
        if not 1<=len(x)<=4 or not all(type(v)is str and len(v)<=256 for v in [*x,y]):return []
        if examples and len(x)!=len(examples[0][0]):return []
        if key(x)in seen:
            if seen[key(x)]!=y:return []
            continue
        seen[key(x)]=y
        examples.append((x,y,r))
    return examples if 3<=len(examples)<=128 else []

def remembered(memory,project,defs,target):
    # Re-derive the candidate from recorded examples. Never compile a stored program from disk.
    if not memory.exists():return []
    verified=[]
    for f in sorted(memory.glob("*.json"))[:64]:
        rec=read(f)
        if key(rec)!=f.stem or rec.get("revision")!=project.revision:continue
        name=rec["symbol"]
        if name==target or name not in defs:continue
        rows=records(project,name,defs)
        if not rows or key(rows)!=rec["evidence"]:continue
        shown=[[x,y]for x,y,_ in rows]
        choices=Engine(archive()).predict(shown[:2])["ranked"]
        for q in choices:
            if key(q["source"])==rec["program"]and all(d.execute(q["parts"],x)==y for x,y in shown):
                verified.append((f.stem,q["parts"],shown));break
    return verified

def investigate(project,request,protected,memory,remember=False):
    defs=providers(project)
    candidates=[name for name in defs if not name.startswith(("_","test"))]
    ranks,split=locate(request,candidates)
    out=dict(status="hold",authority=None,revision=project.revision,external_changes=0,ranking=ranks[:5])
    def hold(reason):return dict(out,reason=reason)
    if split:return hold("Different likely owner for the short and full request")
    name=ranks[0]["symbol"]
    if len(defs[name])!=1 or defs[name][0]in protected:return hold("Ambiguous or protected owner")
    rows=records(project,name,defs)
    if len(rows)<3:return hold("Need three distinct owned string examples with consistent input roles")
    initial=[[x,y]for x,y,r in rows[:2]]
    # Reserve the last independent example for verification only.
    calls=[x for x,y,r in rows[2:-1]][:12]
    attention=intent_bridge.attend([request])[0]
    scout=Engine().predict(initial,120,attention)
    probe=experience.query([scout],calls)
    out.update(symbol=name,visible=[r for x,y,r in rows[:2]],initial_candidates=len(scout["ranked"]))
    # The scout does not need external information for ranking, but every preview needs evidence.
    estimates=discovery_risk.Scorer(WEIGHTS,RECEIPTS)
    risk=estimates.predict(initial,scout)
    need=probe is not None or risk is None or risk<.75 or len(scout["ranked"])>1
    if need:
        episodes=remembered(memory,project,defs,name)
        base=archive()
        bank=base
        if episodes:
            extras,_=experience.learn(base,episodes)
            bank=base+extras[len(base):]
        engine=Engine(bank)
        current=engine.predict(initial,1200,attention)
        out.update(experience=dict(path="verified archive",operations=len(bank),peer_episodes=len(episodes),
                    archive=sha(WEIGHTS/"expanded.json"),reason="uncertainty or missing program"))
    else:
        bank=[];engine=Engine();current=scout
    # Let the description propose alternatives. Independent evidence may favor a simpler reading.
    neutral=engine.predict(initial,1200 if need else 120)
    def merge(primary,control):
        seen=set();alternatives=[]
        for item in [*primary["ranked"],*control["ranked"]]:
            if item["source"]in seen:continue
            seen.add(item["source"]);alternatives.append(item)
        return dict(primary,ranked=alternatives)
    first=experience.select(current)
    out.update(initial_program=first["source"]if first else None,advisory_score=estimates.predict(initial,current))
    current=merge(current,neutral)
    pool=list(rows[2:-1][:12])
    acquired=[]
    evidence=list(initial)
    while pool and len(acquired)<3:
        q=experience.query([current],[t[0]for t in pool])
        if q is None:break
        x,y,proof=pool.pop(q)
        evidence.append([x,y])
        candidate=experience.select(current)
        survivors=[v for v in current["ranked"]if d.execute(v["parts"],x)==y]
        rejected=bool(candidate and d.execute(candidate["parts"],x)!=y)
        acquired.append(dict(origin=proof,observation=[x,y],refuted=rejected))
        if survivors:current=dict(current,ranked=survivors)
        else:
            current=merge(engine.predict(evidence,2400,attention),engine.predict(evidence,2400))
    # Resolve surviving ties by eliminating gratuitous transformations after a disproof.
    if any(v["refuted"]for v in acquired):
        current["ranked"].sort(key=lambda r:(len(r["parts"]),r["steps"],len(r["source"])))
    candidate=experience.select(current)
    out["acquired"]=acquired
    if not candidate:return hold("No supported program. More verified behavior or new operations are needed")
    out.update(operations=[dict(id=h,origin=bank[h]["origin"],pattern=bank[h]["ops"])for h in candidate["macros"]])
    replay=verify(candidate["source"],[[x,y]for x,y,r in rows])
    out.update(replay=replay,unseen_checks=len(rows)-2-len(acquired))
    if not replay["ok"]:return hold("Printed program failed separate evidence")
    out.update(status="research preview",function=candidate["source"],scope="Examples only. Intent is unconfirmed.")
    if remember:
        rec=dict(revision=project.revision,symbol=name,evidence=key(rows),program=key(candidate["source"]))
        out["episode"]=seal(memory/(key(rec)+".json"),rec)
    return out

def run(root,request,protect=(),remember=False):
    root=Path(root).resolve()
    project=Project.scan(root)
    require(set(protect)<=set(project.files),"Unknown protected path")
    memory=WEIGHTS/"project-memory"/key(str(root))
    require(not memory.resolve().is_relative_to(root),"Memory must be outside project")
    result=investigate(project,request,set(protect),memory,remember)
    require(project.revision==Project.scan(root,project.name,project).revision,"Project changed")
    return result

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project");parser.add_argument("request")
    parser.add_argument("--protect",action="append",default=[])
    parser.add_argument("--remember",action="store_true",help="Save an evidence-bound local receipt")
    opts=parser.parse_args()
    print(json.dumps(run(opts.project,opts.request,opts.protect,opts.remember),indent=2))
if __name__=="__main__":
    try:main()
    except (ValueError,TypeError,SyntaxError,KeyError,OSError)as exc:raise SystemExit("Stopped · "+str(exc))
