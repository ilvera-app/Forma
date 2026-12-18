from __future__ import annotations

import numpy as np
from collections import defaultdict, Counter
from .freeze import *
from .programs import Removed
from forma.experience import path_features,territory
from forma.mind import Mind
from forma.train import Comparison


def run():
    frozen()
    models=dict(shared=Mind(),no_context=Removed(),local=Comparison("local"),separate=Comparison("separate"))
    archived={d["id"]:d for d in read(GROUND/"focus-predictions.json")}
    rows=[]
    for ident,item in archived.items():
        repo=item["project"]
        if territory(repo)!="transfer":
            continue
        paths,x,prior=path_features(ident)
        where=GROUND/"indexes"/f"{ident}.npz"
        if not where.exists():
            where=GROUND/"unseen"/f"{ident}.npz"
        with np.load(where,allow_pickle=False)as data:
            full=data["paths"].tolist()
        emitted={name:[full[i]for i in item["ranks"][name][:5]]for name in ("bm25","passage","same_list","source")}
        times={}
        for name,model in models.items():
            t=time.perf_counter()
            top=model.read("locate",x).order()[:5]
            times[name]=(time.perf_counter()-t)*1000
            emitted[name]=[paths[i]for i in top]
        rows.append(dict(id=ident,project=repo,source=sha(where),available=paths,top=emitted,
                         timing_ms=times,all_files=len(full)))
    path=DATA/"focus.json"
    seal(path,rows) if not path.exists()else require(
        [r["top"]for r in read(path)]==[r["top"]for r in rows],"Changed ranks")
    require(len(rows)==330,"Incomplete transfer cohort")
    grades={r["id"]:r for r in read(GROUND/"focus-grades.json")}
    scored=[]
    for ex in rows:
        meta=grades[ex["id"]]
        gold=set(meta["gold"])
        require(gold and meta["repo"]==ex["project"],"Mismatched change")
        outcomes={}
        for k,r in ex["top"].items():
            outcomes[k]=dict(first=int(bool(set(r[:1])&gold)),any5=int(bool(set(r)&gold)),all5=int(set(r)>=gold))
        scored.append(dict(id=ex["id"],repo=ex["project"],methods=outcomes,total=len(gold),
                 available=int(bool(set(ex["available"])&gold)),all_available=int(set(ex["available"])>=gold)))
    projects=sorted({r["repo"] for r in scored})
    summary={}
    for k in rows[0]["top"]:
        counts={m:sum(r["methods"][k][m]for r in scored) for m in ("first","any5","all5")}
        counts["projects_average"]=float(np.mean([np.mean([r["methods"][k]["any5"]for r in scored if r["repo"]==p])
                                                      for p in projects]))
        if k in models:
            counts["ms"]=np.percentile([r["timing_ms"][k]for r in rows],[50,95]).tolist()
        summary[k]=counts
        print(k,counts["first"],counts["any5"],counts["all5"])
    sizes=dict(n=len(scored),projects=len(projects),available=sum(r["available"]for r in scored),
               all_available=sum(r["all_available"]for r in scored),possible_files=sum(r["all_files"]for r in rows))
    print(sizes)
    stamp("focus",dict(summary=summary,cohort=sizes,results=scored),{"proposals":path})


if __name__=="__main__":
    run()
