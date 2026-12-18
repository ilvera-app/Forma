"""Post-score analysis of search coverage and cost. No new training labels."""
from __future__ import annotations

import ast
import sys
import zipfile
from collections import Counter
import statistics
import numpy as np
from .repair_inputs import ROOT,REPORT,ARCHIVE,RELEASE,content
from .repair_submit import pins,STRATEGIES
from .repair_judge import compare_ast
from forma import lab
from forma.repair import approved,propose,teacher
from forma.paths import read,key,digest,require,sha,seal,save,atomic,canonical


def analyze():
    require(pins()==read(REPORT/"method.json")and sha(RELEASE)==ARCHIVE,"Wrong study")
    scored=read(REPORT/"results.json")
    visible=read(ROOT/"public.json")
    hidden=read(ROOT/"separate"/"judge.json")
    cost={k:[]for k in STRATEGIES}
    curves={k:{}for k in STRATEGIES}
    coverage=Counter()
    for r in scored["details"]:
        prediction=read(ROOT/"predicted"/(str(r["id"])+".json"))
        if not prediction["summary"]:continue
        for k in STRATEGIES:
            solution=r["methods"][k]
            seq=prediction["summary"]["order"][k]
            hits=[i+1 for i,q in enumerate(seq)if q in prediction["methods"][k]["verified"]]
            position=min(hits)if hits else None
            first=seq[position-1]if position else None
            require(first==solution["pick"]or k=="full","Incorrect ranking")
            cost[k].append(dict(first=position,selected=seq.index(solution["pick"])+1 if solution["pick"]else None,
                          strict=solution["strict"],total=len(seq)))
    for k,data in cost.items():
        for n in (1,4,8,16,32,64):
            curves[k][n]=dict(cap=n,matched_visible=sum(bool(t["first"]and t["first"]<=n)for t in data),
              strict_top_selected=sum(bool(t["strict"] and t["selected"]and t["selected"]<=n)for t in data),
              probes_if_stopped=sum(min(n,t["first"]or t["total"])for t in data))
    with zipfile.ZipFile(RELEASE)as z:
        for t,h,r in zip(visible,hidden,scored["details"],strict=True):
            require(t["id"]==r["id"]==h["id"],"Reordered")
            first=read(ROOT/"predicted"/(str(t["id"])+".json"))
            if not first["summary"]:
                coverage["outside interface"]+=1
                continue
            if r.get("baseline_hit"):
                coverage["no visible failure"]+=1
                continue
            actual=content(z,h["path"]).decode()
            bank,order,stats=propose(t["code"],t["name"],first["summary"]["baseline"]["coverage"],
                                     teacher(),maximum=2500)
            matches=[k for k,item in bank.items()if compare_ast(item.source,actual,t["name"])]
            if not matches:label="no exact edit present"
            elif r["methods"]["full"]["same_tree"]:label="selected exact solution"
            elif set(matches)&set(first["methods"]["full"]["verified"]):label="eligible but lower ranked"
            elif set(matches)&set(first["summary"]["order"]["full"]):label="candidate failed a check"
            else:label="outside budget"
            coverage[label]+=1
    save(REPORT/"diagnostic.json",dict(version=sha(__file__),graded=sha(REPORT/"results.json"),
              curve=curves,opportunity=coverage,cost=cost,scope="post-score ranks of final choices only"))
    print(coverage)
    for k,values in curves.items():print(k,*[v["strict_top_selected"]for v in values.values()])


if __name__=="__main__":
    analyze()
