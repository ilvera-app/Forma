"""Remember unfinished work without silently carrying one brief into the next.

Open questions are hypotheses produced by a particular episode. Historical
commitments and observations live in the event log. Retiring a question
never changes those records or announces that its premise is true.
"""
from __future__ import annotations

from dataclasses import dataclass

from .paths import key,require


def frame(project,episode,person,subjects,contract,family="code"):
    return dict(episode=episode,revision=project.revision,project=key(project.name),
               audience=key([project.name,person]),person=key(person),family=family,
               roles=sorted({key(tuple(r))for r in subjects}),assumptions=key(contract))


def eligible(question,context):
    anchor=question.get("context")
    if anchor is None:return question["source"]==context["episode"]
    return anchor==context and question.get("status","active")=="active"


def partition(old,context):
    current=[]
    dormant=[]
    transitions=[]
    for q in old:
        if eligible(q,context):
            current.append(q)
            continue
        anchor=q.get("context")
        if not anchor:reason="unscoped earlier question"
        elif anchor["audience"]!=context["audience"]:reason="different person"
        elif anchor["family"]!=context["family"]:reason="another activity"
        elif anchor["revision"]!=context["revision"]:reason="source revision changed"
        elif set(anchor["roles"]) & set(context["roles"]):
            reason="revisited under new conditions"if anchor["assumptions"]!=context["assumptions"]else "later investigation"
        else:reason="different task"
        if q.get("status")!="shelved":
            transitions.append(dict(question=q["id"],previous=q["source"],reason=reason,
                    at=context["episode"],settled=False))
        dormant.append(dict(q,status="shelved",reason_for_pause=q.get("reason_for_pause",reason)))
    return current,dormant,transitions


@dataclass
class Agenda:
    focus:list
    queue:list
    record:dict


def update(character,context,old,discovered=(),worked=None,limit=48):
    require(0<limit<=128 and context["episode"],"Invalid agenda")
    current,aside,transitions=partition(old,context)
    next_questions={}
    for q in current:
        if worked and q["id"]==worked:q=dict(q,cost=q["cost"]+1)
        next_questions[q["question"]]=q
    for q in discovered:
        require(q["permission"]is None,"A question cannot grant power")
        previous=next_questions.get(q["question"])
        # Rotate a repeated question only within the same conditions.
        effort=max(q["cost"],previous["cost"])if previous else q["cost"]
        next_questions[q["question"]]=dict(q,cost=effort,context=context,status="active")
    ordered=character.intentions(list(next_questions.values()))
    kept=[*ordered,*aside][:limit]
    return Agenda(ordered[:limit],kept,dict(context=context,transitions=transitions,
            pending=len(ordered),shelved=len(aside),archived=max(0,len(ordered)+len(aside)-limit),
            permission=None))
