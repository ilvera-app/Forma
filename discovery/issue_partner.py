"""Review-only issue proposals. Expose deferred obligations and avoid crash-only claims."""
from .grounded_repair import experiment,context
from .shared_boundary import check,ungrounded
from .review_repair import review
from .contrast_contract import reconsider

def decide(files,text,p,results):
    if "goal"not in p:return dict(status="no reproducible intent",edit=None)
    goal=p["goal"]
    if goal["op"]=="completes":
        return dict(status="needs independent expected behavior",edit=None,observation=goal)
    if goal.get("reason")=="paired comparison":
        with context():evidence=reconsider(files,p,results["arms"]["active"])
        if not evidence or not evidence["choice"]or evidence["n"]<3:
            return dict(status="insufficient support for analogy",edit=None,evidence=evidence)
        out=review(files,p,dict(arms=dict(active=evidence["choice"])))
        out.update(contrast_count=evidence["n"],alternatives=evidence["options"])
        return out
    deferred=[q for q in p["claims"]if ungrounded(text,q)]
    if deferred:
        answer=check(files,text,p)
        if not answer["proposal"]:return dict(status="unresolved state history",edit=None,deferred=deferred)
        packet=dict(p,claims=[q for q in p["claims"]if q not in deferred])
        out=review(files,packet,dict(arms=dict(active=answer["proposal"])))
        out.update(deferred=deferred,status="review state history"if out["edit"]else "unresolved")
        return out
    return review(files,p,results)

def repair(files,text,budget=96):
    return decide(files,text,*experiment(files,text,budget))
