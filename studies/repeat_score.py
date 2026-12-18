"""Prediction and grading are separate processes. Whole-project input excludes edited target addresses."""
from __future__ import annotations

from collections import Counter,defaultdict
from pathlib import Path
import math
import sys
import time
import numpy as np

from forma.analogy import Edit,propose,split,inspect,original,order,observations
from forma.paths import HOME,MODELS,STATE,key,sha,read,require,seal,save
from forma.mind import Mind
from forma.project import parse_python
from .migrations import SUITE,data,source
from .source_cache import Cache
from .analogies import options,MODEL,REPORT,seed_of,labels,answers,COLLECTION


def literal_at(seed,text):
    lost,gain=original(seed)
    if not lost or lost not in text:
        return None
    return text.replace(lost,gain,1)


def strongest(seed,files,cap=256):
    """Literal span baseline with local token overlap to rank sites. Same suggestion cap."""
    import heapq
    a=set(seed.before)
    old=seed.old.strip()
    lost,gain=original(seed)
    heap=[]
    count=0
    for path,text in files:
        if path==seed.path or not (old in text or lost and lost in text):
            continue
        for line,value in enumerate(text.splitlines(),1):
            if not value.strip() or len(value)>512 or value.lstrip().startswith(("#","//","/*","* ","<!--")):
                continue
            if value.strip()==old:
                new=value[:len(value)-len(value.lstrip())]+seed.new.strip()
            elif lost and lost in value:
                new=literal_at(seed,value)
            else:
                continue
            count+=1
            if len(heap)>=cap and heap[0][0]>=2:
                continue
            b=set(split(value))
            similarity=2 if value.strip()==old else len(a&b)/max(1,len(a|b))
            entry=similarity,-count,path,line,new
            if len(heap)<cap:
                heapq.heappush(heap,entry)
            elif heap[0][:2]<entry[:2]:
                heapq.heapreplace(heap,entry)
    return [dict(path=p,index=line,new=s,prior=score)for score,_,p,line,s in sorted(heap,reverse=True)]


def scoreoptions(x,candidates,model,method):
    if not len(x):
        return []
    if method=="alignment":
        return list(range(len(x)))
    if method=="common":
        p=model.read("repair",x).p
    elif method=="local":
        p=model.read("repair",x,no_context=True).p
    else:
        p=model.read("repair",x).p
    if method=="combined":
        p=p+.075*np.array([r["prior"]for r in candidates])
    return np.argsort(-p,kind="stable").tolist()


def declaration(part):
    paths=[MODEL,MODEL.with_name("revision-local.npz"),MODELS/"common.npz",HOME/"forma/analogy.py",
           HOME/"studies/MIGRATIONS.md",Path(__file__),Path(__file__).with_name("analogies.py"),
           HOME/"forma/revise.py",SUITE/f"{part}-index.json",SUITE/f"{part}-sources.json"]
    return {f.name:sha(f)for f in paths}


def predict(part):
    pins=declaration(part)
    seal(REPORT/f"policy-{part}.json",pins)
    cache=Cache()
    model=Mind(MODEL)
    local=Mind(MODEL.with_name("revision-local.npz"))
    original_mind=Mind()
    strategies={"alignment":model,"learned":model,"combined":model,"common":original_mind,"local":local}
    started=time.perf_counter()
    for j,t in enumerate(data(part)):
        group=t["uid"]
        rec,x=options(part,t)
        rankings={k:scoreoptions(x,rec["options"],m,k)for k,m in strategies.items()}
        seed=seed_of(t)
        baseline=strongest(seed,cache.snapshot(t))
        dest=COLLECTION/part/group/"forecasts.json"
        seal(dest,dict(rankings=rankings,reference=baseline,task=key(t),assembly=key(rec)))
        if (j+1)%40==0:
            print("recorded",part,j+1,round(time.perf_counter()-started,1),flush=True)
    cache.close()
    seal(REPORT/f"predictions-{part}.json",{t["uid"]:sha(COLLECTION/part/t["uid"]/"forecasts.json")
                            for t in data(part)})


def exact(candidate,expected):
    return int(bool(candidate)and split(candidate)==split(expected))


def site(seed,task,model):
    r=task["old"]
    path,line=r["file"],r["line"]
    text=source(r)
    old=text.splitlines()[line-1]
    expected=task["later"]["reference"]
    offers=propose(seed,old,path,line)
    in_line=[p.edit.new for p in offers]
    available=old==seed.old
    ref=literal_at(seed,old)
    basics=dict(copy=exact(seed.new,expected),literal=exact(ref,expected),
                top=exact(in_line[0],expected) if in_line else 0,
                reachable=int(any(exact(s,expected)for s in in_line)),
                exact=int(bool(in_line)and in_line[0]==expected))
    single,x,info=inspect(seed,[(path,text)],model)
    aimed=order(single,"learned")
    def score(l):
        return int(bool(l)and l[0].edit.line==line and exact(l[0].edit.new,expected))
    byfile=dict(top=score(single),learned=score(aimed),
                reachable=int(any(q.edit.line==line and exact(q.edit.new,expected)for q in single)))
    return dict(uid=r["uid"],same_input=available,line=basics,file=byfile)


def counted(records):
    answer={}
    for k in ("line","file"):
        answer[k]=dict(sum((Counter(r[k])for r in records),Counter()))
        for name in records[0][k]:answer[k].setdefault(name,0)
    return dict(n=len(records),**answer)


def score(proposals,target,cache,lookup):
    hits=[]
    first=""
    picked=[]
    checked={}
    for i,c in enumerate(proposals):
        where=c["path"],c["index"]
        if where in target and exact(c["new"],target[where]):
            hits.append((i,where,int(c["new"]==target[where])))
            if not first:first=c["path"]
    unique=lambda k:len({w for i,w,e in hits if i<k})
    if proposals:
        p=proposals[0]
        path=p["path"]
        if path in lookup:
            text=cache.text(lookup[path])
            lines=text.splitlines()
            old=lines[p["index"]-1]
            example=Edit(old,p["new"],path,p["index"])
            next_version=example.revise(text)
            require(example.reverse().revise(next_version)==text,"Inverse mismatch")
            checked=dict(reversible=True,compiled=None)
            if path.endswith(".py"):
                try:
                    compile(next_version,path,"exec",dont_inherit=True)
                    checked["compiled"]=True
                except (ValueError,SyntaxError,RecursionError):
                    checked["compiled"]=False
    ok=int(bool(hits)and hits[0][0]==0)
    loc=int(bool(proposals)and (proposals[0]["path"],proposals[0]["index"])in target)
    return dict(suggested=int(bool(proposals)),success=ok,first_location=loc,
                byte=int(ok and hits[0][2]),within5=unique(5),within20=unique(20),
                any5=int(unique(5)>0),distinct=unique(256),attempted=min(5,len(proposals)),
                excess=min(5,len(proposals))-unique(5),complete5=int(unique(5)==len(target)),
                checked=checked,first_match=hits[0][0]+1 if hits else None)

def group(rows):
    results={}
    for mode in rows[0]["methods"]:
        table=[r["methods"][mode] for r in rows]
        stats={k:sum(r[k]for r in table)for k,v in table[0].items()if k not in ("checked","first_match")}
        stats.update(reversible=sum(v["checked"].get("reversible",False)for v in table),
                     syntax_errors=sum(v["checked"].get("compiled")is False for v in table))
        results[mode]=stats
    return dict(n=len(rows),targets=sum(r["targets"]for r in rows),included=sum(r["included"]for r in rows),
                paths=sum(r["statistics"]["files"]for r in rows),
                timings_ms=np.percentile([r["ms"]for r in rows],[50,95]).tolist(),methods=results)


def grade(part):
    pins=declaration(part)
    require(pins==read(REPORT/f"policy-{part}.json"),"Changed policy")
    forecasts=read(REPORT/f"predictions-{part}.json")
    cache=Cache()
    model=Mind(MODEL)
    records,assisted=[],[]
    truths=answers(part)
    for task in data(part):
        group_id=task["uid"]
        path=COLLECTION/part/group_id/"forecasts.json"
        require(sha(path)==forecasts[group_id],"Changed forecast")
        prediction=read(path)
        doc,_=options(part,task)
        require(key(doc)==prediction["assembly"],"Modified candidates")
        actual=labels(truths[group_id])
        methods={}
        available=cache.files(task)
        for k,ranks in prediction["rankings"].items():
            items=[doc["options"][i]for i in ranks]
            methods[k]=score(items,actual,cache,available)
        methods["substring"]=score(prediction["reference"],actual,cache,available)
        seed=seed_of(task)
        assisted.extend(site(seed,item,model)for item in truths[group_id]["targets"])
        records.append(dict(uid=group_id,project=task["project"],language=task["language"],
                       targets=len(actual),included=sum(f in available for f,j in actual),
                       statistics=doc["statistics"],ms=1000*doc["elapsed"],methods=methods))
    cache.close()
    tables={"all":group(records)}
    for lang in sorted(set(r["language"]for r in records)):
        tables[lang]=group([r for r in records if r["language"]==lang])
    save(REPORT/f"outcome-{part}.json",dict(cohorts=tables,rows=records,assisted=counted(assisted),
                    aided_tasks=assisted,pins=pins,forecasts=key(forecasts)))
    print(part,len(records),"observed",tables["all"]["included"],"assisted",counted(assisted),flush=True)
    for k,v in tables["all"]["methods"].items():
        print(k,v["success"],v["any5"],v["within5"],v["distinct"],v["suggested"],flush=True)


if __name__=="__main__":
    for group0 in sys.argv[2:]:
        (predict if sys.argv[1]=="predict"else grade)(group0)
