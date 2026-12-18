"""A bounded feedback loop with an inferred first response and update expression."""
from __future__ import annotations

from .concepts import INT,Outside,Term,arg,kind
from .motion import scalar,check

TAGS=("accumulate","from_first")


def stepwise(task,row):
    sequence,initial,transition=task.args
    events=sequence.solve(row)
    check(type(events)is list and len(events)<=512,"Sequence outside budget")
    check(all(type(x)is int and x.bit_length()<=128 for x in events),"Expected small integer events")
    local=tuple(row[:14])+(None,)*max(0,14-len(row))
    if task.name=="from_first":
        if not events and task.atom is not None:return scalar(task.atom)
        check(events,"No first observation")
        state=scalar(initial.solve((*local,events[0])))
        items=events[1:]
    else:
        state=scalar(initial.solve(row))
        items=events
    for event in items:
        state=scalar(transition.solve((*local,event,state)))
    return state


def structure(t):
    check(t.name in TAGS and len(t.args)==3,"Expected a reduction")
    sequence,first,step=t.args
    check(sequence.uses<=set(range(12))and first.uses<={14}and step.uses<={14,15},
          "Unbound participant")
    if t.name=="accumulate":check(not first.uses and t.atom is None,"An empty initial response cannot depend on an event")
    if t.atom is not None:scalar(t.atom)
    check(not any(q.name in TAGS or q.name in ("map_each","keep_each","history")
              for f in (first,step)for q in f.parts()),"Unbounded state nesting")
    check(t.size<=128 and t.depth<24,"Large reduction")
    return t


def render_loop(t,source,bindings,fresh):
    from .python_edge import render
    structure(t)
    _,first,op=t.args
    events=fresh("values")
    event=fresh("event")
    total=fresh("result")
    slots=tuple(bindings)+(None,)*(14-len(bindings))+(event,total)
    lines=[f"{events} = {source}",f"if not isinstance({events}, list) or len({events}) > 512:",
           '    raise ValueError("Expected at most 512 integer events")']
    def validate(variable,indent):
        return [f"{indent}if (not isinstance({variable}, int) or isinstance({variable}, bool)",
                f"{indent}        or {variable}.bit_length() > 128):",
                indent+'    raise ValueError("Expected an integer within the supported size")']
    part=events
    if t.name=="from_first":
        lines.extend([f"if not {events}:",'    raise ValueError("A first event is required")',
                      f"{event} = {events}[0]",*validate(event,"")])
        part+="[1:]"
    lines.extend([f"{total} = {render(first,slots)}",*validate(total,""),
                  f"for {event} in {part}:",*validate(event,"    "),
                  f"    {total} = {render(op,slots)}",*validate(total,"    ")])
    if t.atom is not None:
        # Keep a distinct measured empty result. It need not act like the
        # same number seen after a nonempty prefix.
        lines=lines[:3]+[f"if not {events}:",f"    {total} = {t.atom!r}","else:"]+[
                            "    "+line for line in lines[5:]]
    return lines,total
