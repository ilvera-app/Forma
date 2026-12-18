"""Opt-in repair proposals, always subject to review. Never writes to a repository."""
from .grounded_repair import experiment,context
from .review_repair import review
from .contrast_contract import reconsider

def repair(files,text,budget=96):
    p,results=experiment(files,text,budget)
    if p.get("goal",{}).get("reason")!="paired comparison":
        return review(files,p,results)
    with context():
        evidence=reconsider(files,p,results["arms"]["active"])
    if not evidence or not evidence["choice"]or evidence["n"]<3:
        return dict(status="insufficient support for analogy",edit=None,evidence=evidence)
    proposal=evidence["choice"]
    reviewed=review(files,p,dict(arms=dict(active=proposal)))
    reviewed.update(contrast_count=evidence["n"],alternatives=evidence["options"])
    return reviewed
