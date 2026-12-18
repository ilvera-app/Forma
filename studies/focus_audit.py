"""Post-score diagnostics. No fitted weights and no revised primary scores."""
import re
from collections import Counter
from itertools import combinations
from .focus_teacher import examples
from .focus_sources import OUT,LOCAL
from .cross_descriptions import norm,snake,strings
from .focus_grade import pairs
from forma.paths import *

def language():
    docs=read(LOCAL/"roles.json");answers=read(LOCAL/"readings.json")
    freq=Counter(norm(n)for items in docs.values()for n,d,f in items)
    result={}
    for mode in ["all","unique","clean","changed","fresh_unique"]:
        grp=[]
        for g,items in docs.items():
            for j,(n,d,f)in enumerate(items):
                require(not re.search(r"\b"+re.escape(n)+r"\b",d,re.I),"Identifier present")
                if mode=="unique"and freq[norm(n)]>1:continue
                if mode=="fresh_unique"and(not f or freq[norm(n)]>1):continue
                if mode=="clean"and ("operation"in d or chr(96)in d):continue
                if mode=="changed"and strings(snake(n),d)[1]==d:continue
                grp.append([answers[g][t][2*j+1][0]==j for t in ("old","blend_pair","focus")])
        a,b,c=zip(*grp)
        result[mode]=dict(n=len(grp),old=sum(a),blend=sum(b),focus=sum(c),against_blend=pairs(c,b))
    return result

def coding():
    tasks=read(OUT/"challenge-tasks.json")
    details=read(LOCAL/"verification.json");public=read(LOCAL/"challenge.json")
    results=read(LOCAL/"review.json")
    def fingerprint(rows):return key(sorted(key(x)for x in rows))
    prior=set();shown=set();training=set()
    for name,p,rows in examples():
        prior.add(fingerprint(rows));training.update(map(key,rows))
        shown.update(fingerprint(q)for q in combinations(rows,2))
    def audit(v,h):
        matches=0;paired=0;collision=0;full=0
        for k,r in v.items():
            require(fingerprint(r+h[k])not in prior,"Whole-task collision")
            require(not set(key(x)for x,y in r)&set(key(x)for x,y in h[k]),"Visible input repeated")
            matches+=any(key(x)in training for x in h[k])
            paired+=fingerprint(r)in shown
            collision+=any(key(x)in training for x in r+h[k])
            full+=all(key(x)in training for x in r+h[k])
        return dict(n=len(v),any_shared=collision,visible_pair=paired,any_hidden=matches,all_rows=full)
    past=audit(read(LOCAL/"visible.json"),{k:r["later"]for k,r in read(LOCAL/"later.json").items()})
    current=audit(public,{k:r["check"]+r["final"]for k,r in details.items()})
    report={}
    for label in ("all","no_sorts","sorts","no_shared_row_or_sorts","no_sort_effect","no_shared_inputs"):
        picked=[]
        for r in tasks:
            k=r["task"]
            is_sort=r["source"][1].startswith("sorts/")
            if label=="no_sorts"and is_sort or label=="sorts"and not is_sort:continue
            u=public[k]+details[k]["check"]+details[k]["final"]
            if label=="no_shared_row_or_sorts"and(is_sort or any(key(a)in training for a in u)):continue
            if label=="no_sort_effect"and all(len(x)==1 and type(x[0])is list and type(y)is list and
                sorted(map(key,x[0]))==sorted(map(key,y))for x,y in u):continue
            if label=="no_shared_inputs"and any(key(x)in train_inputs for x,y in u):continue
            picked.append(r)
        def record(tag):
            return {field:sum(r[tag][field]for r in picked)for field in
                  ("all_before","after","refuted","caught","wrong_after","high","high_right")}
        report[label]=dict(n=len(picked),**{t:record(t)for t in ("simple","focus","within")},
            offers=sum(r["offered"]for r in picked),possible=sum(r["possible"]for r in picked))
    counts=Counter()
    for i in range(4):
        for run in read(OUT/f"review-{i}.json")["runs"]:
            counts.update({k:run[k]for k in ("versions","unknown","observed")})
    return dict(first=past,second=current,slices=report,counts=counts)

if __name__=="__main__":
    train_inputs={key(x)for name,p,rows in examples()for x,y in rows}
    result=dict(script=sha(__file__),language=language(),code=coding())
    print(seal(OUT/"audit.json",result))
    print(result["code"]["first"],result["code"]["second"],result["code"]["counts"])
    for k,d in result["code"]["slices"].items():print(k,d["n"],d["focus"])
