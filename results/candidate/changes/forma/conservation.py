"""Question a new operation with no distinguishing support for changing a grounded relation."""
from __future__ import annotations

from .concepts import kind,same,execute
from .reason import distinguish,interventions
from .paths import key


def grounded(v):
    # A confirmed internal observation or a later checked preview can support
    # a hypothesis. Neither can set policy or authorize its reuse.
    return v.get("authority") is None and bool(v.get("confirmation") or
                    (v.get("candidate") and v.get("support")))


def revisit(sit,recalled,reasons,memories,cap,deadline):
    """Use only the current examples to identify a mostly successful older explanation.

    The first learning event had no information about the next request.
    A role binding changes how every candidate is interpreted here. Neither
    a prior approval nor the proposed value transfers to these examples.
    """
    from .concepts import Term,arg
    from .paths import require
    import time
    options={}
    archive={(r["ancestry"],r["id"]):r for r in memories if grounded(r)}
    for ref in reasons:
        if ref.get("scope")!="episodic":continue
        row=archive.get((ref.get("source"),ref.get("prior")))
        if row:options[ref["plan"]]=(ref,row)
    candidates=[]
    charged=0
    if not options or len(sit.rows)<3:return None,[],None,0
    for code in recalled:
        if charged>=cap or (deadline and time.monotonic()>deadline):break
        t=Term.read(code)
        if t.identity not in options:continue
        proposal=sit.observe(t)
        charged+=1
        if not proposal:continue
        ref,experience=options[t.identity]
        good=[j for j,(u,v)in enumerate(zip(proposal.values,sit.target,strict=True)) if same(u,v)]
        distinct={key(sit.rows[i]) for i in good}
        if len(good)==len(sit.rows):return None,[],None,charged
        if len(distinct)<2 or 2*len(good)<len(sit.rows):continue
        candidates.append((-len(distinct),-len(good),t.size,t.identity,t,ref,experience,good))
    if not candidates:return None,[],None,charged
    _,_,_,_,anchor,link,record,good=min(candidates,key=lambda row:row[:4])
    alternatives=[]
    slots=[arg(i)for i in link["roles"]]
    require(Term.read(record["relation"]).substitute(slots).identity==anchor.identity,"Changed earlier proposal")
    for option in record.get("alternatives",[]):
        former=Term.read(option["term"])
        require(former.identity==option["id"],"Corrupt competing explanation")
        revised=former.substitute(slots)
        if revised.identity!=anchor.identity:alternatives.append(revised.code)
    note=dict(scope="earlier behavior partly agrees",source=record["ancestry"],plan=anchor.identity,
              roles=link["roles"],support=len(good),reopened=[j for j in range(len(sit.rows))if j not in good],
              alternatives=[Term.read(v).identity for v in alternatives],verified_here=False)
    return anchor,alternatives,note,charged


def contrary(smaller,larger,situation):
    """The proposed input is a question, never a desired outcome."""
    for row in interventions(situation,64):
        first=execute(smaller,[row])
        second=execute(larger,[row])
        if first and second and not same(first[0],second[0]):
            return dict(arguments=list(row),prior=first[0],alternative=second[0],answer=None,
                        origin="hypothetical intervention")
    types=tuple(kind(x)for x in situation.rows[0])
    try:
        out=distinguish(smaller,larger,types,bound=10,timeout=90)
        if out.get("result")=="equivalent within bound":out=distinguish(smaller,larger,types,timeout=90)
    except (ValueError,TypeError,KeyError,ZeroDivisionError,OverflowError,IndexError):return None
    if out.get("result")=="distinct":
        return dict(arguments=out["input"],prior=out["outputs"][0],alternative=out["outputs"][1],
                    answer=None,origin="bounded counterexample")
    return None


def examine(board,checks,skills):
    # Eligibility is earned by checking the candidate on the new examples,
    # its actual output bytes and every current implementation constraint.
    legal=[v for v in board.options if checks[v.candidate]["decision"]["satisfied"]]
    if len(legal)<2:return None
    documented={(v["ancestry"],v["id"])for v in skills if grounded(v)}
    earlier={m["plan"]:m for m in board.recalled if m.get("scope")=="episodic"
             and (m.get("source"),m.get("prior"))in documented}
    if not earlier:return None
    pairs=[]
    for base in legal:
        if base.term.identity not in earlier:continue
        for other in legal:
            if other.term.size<=base.term.size:continue
            if (other.measures["method"]["preference"]or 0.)>(base.measures["method"]["preference"]or 0.):continue
            if not any(t.identity==base.term.identity for t in other.term.parts()):continue
            pairs.append((base,other))
    if not pairs:return None
    first=legal[0]
    selected=[(a,b)for a,b in pairs if a is first or b is first]
    if not selected:return None
    # Compare one material difference rather than treating many near-duplicates as votes.
    base,other=min(selected,key=lambda p:(p[0].term.size,-p[0].utility,-p[1].utility,p[1].term.size))
    link=earlier[base.term.identity]
    example=contrary(base.term,other.term,board.sit)
    return dict(name=board.goal.name,prior=base.candidate,alternative=other.candidate,previous=link["source"],
             smaller=base.term.identity,added=other.term.identity,initial=first.candidate,
             observed=board.sit.source,question=example,authority=None,
             reason="A previously measured relationship fits all current examples without the extra operation.")


def reconsider(boards,checks,skills):
    summaries=[]
    for board in boards:
        detail=examine(board,checks,skills)
        if detail is None:continue
        summaries.append(detail)
        # Reordering the already eligible choices cannot override an explicit selection.
        # Keep the original ranking in the earlier recorded proposal event.
        prior=next(c for c in board.options if c.candidate==detail["prior"])
        board.options=sorted(board.options,key=lambda c:c is not prior)
    return summaries


def explanation(case):
    name=case["name"]
    exp=case["question"]
    if not exp:return None
    def text(v):
        out=repr(v)
        return out if len(out)<=48 else out[:44]+" ..."
    args=", ".join(text(x)for x in exp["arguments"])
    return (f"{name}({args}) could return {text(exp['prior'])} or {text(exp['alternative'])}. "
            "No observed answer distinguishes them.")
