"""Opt-in issue-to-proposal API. Input is a Python source mapping and a report only."""
from .active_report import probe
from .issue_inference import infer
from .issue_analogy import strengthen,attempt
from .value_repair import solve
from .guard_transfer import search as transfer
from .growth_repairs import rank,search,catalogue
from .field_think import outcomes,normalize,judge
from .constrained_fit import Constrained
from .structural_growth import features,P
from forma.paths import read,key,sha,require
import numpy as np

def diagnose(files,brief):
    packet=probe(files,brief)
    # A stronger expected-result claim can be unobservable during a crash.
    # Retain evidence of the original failure and check the stronger goal at replay.
    if "test"not in packet:packet=infer(files,brief)
    return packet

def repair(files,brief):
    packet=diagnose(files,brief)
    if "test"not in packet:return dict(status="unresolved report",stats=packet["stats"],edit=None)
    packet["source"]=files
    p=packet["test"]
    goal=strengthen(brief,p)
    controls=packet["controls"]
    suite=[goal]+[q["test"]for q in controls]
    def confirm(proposal):
        if not proposal or not proposal.get("edit"):return None
        check=outcomes(files,suite,[proposal])[0]
        if not check or len(check)!=len(suite)or judge(goal,check[0])!="pass":return None
        if not normalize(check[0])or normalize(check[0])==normalize(packet["baseline"]):return None
        if any(normalize(v)!=c["observed"]for v,c in zip(check[1:],controls)):return None
        return dict(status="provisional",edit=proposal["edit"],op=proposal["op"],goal=goal,
                    stats=packet["stats"],controls=len(controls),observed=normalize(check[0]))
    def candidates():
        yield attempt(files,brief,packet)
        yield solve(packet,brief)
        sample=dict(test=goal,old=normalize(packet["baseline"]),controls=[dict(v,origin="project")for v in controls])
        yield transfer(files,sample,packet["baseline"]["lines"])["proposal"]
        a,x=catalogue(packet)
        if not a:return
        z=[]
        indexes=[]
        for path in dict.fromkeys(e["edit"][0]for e in a):
            ids=[j for j,e in enumerate(a)if e["edit"][0]==path]
            z.append(features(files[path],None,[a[j]for j in ids],x[ids]))
            indexes.extend(ids)
        data=a,np.vstack(z)[np.argsort(indexes)]
        file=P/"restart/constrained-5.npz"
        require(sha(file)==read(file.parent/"pred.json")["constrained"][-1]["sha"],"checkpoint")
        net=Constrained.restore(file)
        ids=rank(data,net,72)
        yield search(dict(packet,test=goal),data,ids,{})
    for candidate in candidates():
        result=confirm(candidate)
        if result:return result
    return dict(status="unresolved repair",stats=packet["stats"],goal=goal,edit=None)
