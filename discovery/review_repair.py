"""Public interface. Distinguish a requested exception from a new unrelated crash."""
from .grounded_repair import experiment,context,outcomes,judge,normalize
from .inquest import neighborhood,observe
import itertools

def classify(goal,prior,now):
    if not normalize(prior)or not normalize(now):return "unknown"
    if normalize(prior)==normalize(now):return "stable"
    if prior["phase"]=="value"and now["phase"]=="observe":
        if goal["op"]=="raises"and now["error"]==goal["want"]:return "boundary"
        return "regression"
    return "changed"

def review(files,p,results):
    if "goal"not in p:return dict(status="no reproducible intent",edit=None)
    goal=p["goal"]
    result=dict(status="unresolved",goal=goal,edit=None)
    proposal=results["arms"]["active"]
    if not proposal["edit"]:
        # For an explicit exception contract a newly raised exception of that kind
        # can be desired on related inputs. Flag the boundary for human review.
        if goal["op"]!="raises":return result
        proposal=results["arms"]["first"]
        if not proposal["edit"]:return result
    anchors=[goal]+p["claims"]
    suite=anchors+[c["test"]for c in p["controls"]]
    with context():
        for _ in range(2):
            out=outcomes(files,suite,[proposal])[0]
            if not out or len(out)!=len(suite):return result
            if any(judge(q,r)!="pass"for q,r in zip(anchors,out)):return result
            if any(normalize(v)!=c["observed"]for v,c in zip(out[len(anchors):],p["controls"])):return result
        neighbors=list(itertools.islice(neighborhood(goal),24))
        counts={}
        if neighbors:
            before=observe(files,neighbors)
            after=outcomes(files,neighbors,[proposal])[0]
            if not after or len(after)!=len(neighbors):return result
            for a,b in zip(before,after,strict=True):
                tag=classify(goal,a,b)
                counts[tag]=counts.get(tag,0)+1
        result.update(probes=counts,controls=len(p["controls"]))
        if counts.get("regression"):return result
        result.update(status="review boundary"if counts.get("boundary")else "provisional",edit=proposal["edit"])
        return result

def repair(files,text,budget=96):
    p,results=experiment(files,text,budget)
    return review(files,p,results)
