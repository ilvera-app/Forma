"""An explicit preference for less needless work among independently eligible alternatives."""
from __future__ import annotations

from collections import Counter

from .concepts import same,execute,Term
from .reason import interventions
from .paths import key,canonical

ALLOCATION={"indexes","map_each","keep_each","order","fields","unique","append","reverse","prefix","suffix"}
PASSES=ALLOCATION|{"least","greatest","total","some","every","join","count","history","accumulate","from_first"}


def complexity(t):
    parts=tuple(t.parts())
    literals=Counter(z.identity for z in parts if z.name=="literal")
    material=sum(z.name in ALLOCATION for z in parts)
    loops=sum(z.name in PASSES for z in parts)
    return (material,loops,t.size),literals


def expands(sit):
    seen={key(row)for row in sit.rows}
    extra=list(interventions(sit,24))
    seen.update(map(key,extra))
    for j,x in enumerate(sit.rows[0]):
        if type(x)is not int:continue
        for sign in (-1,1):
            t=list(sit.rows[0]);t[j]=sign*513
            if key(t)not in seen:
                seen.add(key(t));extra.append(t)
    return extra


def advice(board,legal):
    """Distinguish a prediction about future cost from an actual regression."""
    if len(legal)<2 or board.goal.old:return
    top=legal[0]
    prior=top.term
    earlier,constants=complexity(prior)
    if not earlier[0]or not prior.uses:return
    if any(v.get("scope")in ("earlier decision on this subject","new projection of previous state")
                       for v in board.recalled):return
    eligible=[]
    for opt in legal[1:]:
        c,numbers=complexity(opt.term)
        if c[0]>=earlier[0] or c[1]>earlier[1]or c[2]>=earlier[2]:continue
        if nsub(numbers,constants)or opt.term.uses!=prior.uses:continue
        if (opt.measures["method"]["preference"]or 0.)<(top.measures["method"]["preference"]or 0.):continue
        eligible.append((c,opt))
    if not eligible:return
    rows=expands(board.sit)
    before=[execute(prior,[w])for w in rows]
    for cost,candidate in sorted(eligible,key=lambda v:(v[0],-v[1].utility)):
        after=[execute(candidate.term,[w])for w in rows]
        if any(a and not b for a,b in zip(before,after,strict=True)):continue
        added=sum(a is None and b is not None for a,b in zip(before,after,strict=True))
        if not added:continue
        question=None
        for w,a,b in zip(rows,before,after,strict=True):
            if a and b and not same(a[0],b[0]):
                question=dict(arguments=list(w),previous=a[0],alternative=b[0],answer=None)
                break
        return candidate,dict(previous=prior.identity,selected=candidate.term.identity,
                   original=list(earlier),smaller=list(cost),experiments=len(rows),available=added,
                   separation=question,observations=key([rows,before,after]),permission=None,
                   reason="Fewer materialized sequences and more simulated inputs within the representation limits")


def nsub(x,y):return bool(x-y)


def reorder(board,checks):
    legal=[v for v in board.options if checks[v.candidate]["decision"]["satisfied"]]
    result=advice(board,legal)
    if not result:return None
    candidate,why=result
    candidate.measures["resource_preference"]=why
    board.options.sort(key=lambda c:c is not candidate)
    return dict(name=board.goal.name,**why)
