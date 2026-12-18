"""Condition a later decision on a specific, previously tested hypothesis.

Only source identity and contained evidence permit direct reuse. Other local
and remote experiences may still suggest relations via the learned library.
"""
from __future__ import annotations

from collections import Counter
import math
import time

from .concepts import BOOL, OPS, Term, arg, kind, literal, local_changes, same
from .imagine import ATOMS
from .paths import key, require


def contract(project, goal, request, direction, protected, requirements, person):
    return key([project.name,goal.path,goal.name,tuple(goal.names),project.manifest.get(goal.path),
                key(request),direction,sorted(protected),requirements,person])


def support(goal):
    return sorted({key((x,y)) for x,y in goal.examples})


def lookup(records, context, goal):
    if not context:
        return None
    facts = set(support(goal))
    for entry in reversed(records):
        if entry.get("subject") != context or not entry.get("support"):
            continue
        if not set(entry["support"]).issubset(facts):
            # A different contract superseded the previous evidence.
            return None
        t = Term.read(entry["relation"])
        require(t.identity == entry["id"], "Corrupt previous proposal")
        if t.uses <= set(range(len(goal.names))):
            return entry
    return None


def output_type(t, types):
    if t.name == "literal":
        return kind(t.atom)
    if t.name == "input":
        return types[t.atom] if t.atom < len(types) else None
    if t.name not in OPS:
        return None
    ins = tuple(output_type(c,types) for c in t.args)
    if not OPS[t.name].accepts(ins):
        return None
    if t.name == "choose":
        return ins[1] if ins[1] == ins[2] else None
    return OPS[t.name].output(ins)


def extensions(prior, atoms, types, target):
    """Apply one ordinary operator with the earlier prediction as a participant."""
    for fn, op in OPS.items():
        if op.arity == 1:
            yield Term(fn, (prior,))
    for part in atoms:
        for name, spec in OPS.items():
            if spec.arity == 2:
                yield Term(name, (prior,part))
                if not spec.symmetric:
                    yield Term(name, (part,prior))
    if output_type(prior,types) == target:
        for flag in atoms:
            if output_type(flag, types) == BOOL and flag.uses:
                for other in atoms:
                    if output_type(other,types) == target:
                        yield Term("choose",(flag,prior,other))
                        yield Term("choose",(flag,other,prior))


def competitors(entry,goal):
    """The parent record already passed subject and support containment checks."""
    result={}
    if entry:
        for record in entry.get("alternatives",[])[:15]:
            t=Term.read(record["term"])
            require(t.identity==record["id"]and bool(record.get("source")),"Invalid earlier alternative")
            if t.identity!=entry["id"]and t.uses and t.uses<=set(range(len(goal.names))):
                result.setdefault(t.identity,t)
    return list(result.values())


def revise(sit, previous, cap, deadline=None, *, others=()):
    """Budget includes testing the previous answer. Every output is checked anew."""
    types = tuple(map(kind,sit.rows[0]))
    elapsed = lambda: deadline is not None and time.monotonic() >= deadline
    seen = set()
    good = []
    attempts = 0

    def check(t):
        nonlocal attempts
        seen.add(t.identity)
        attempts += 1
        p = sit.observe(t)
        if p and p.matches:
            p.route = "retested earlier result" if t.identity == previous.identity else "changed earlier relation"
            good.append(p)
        return p

    old = check(previous)
    if elapsed() or cap == 1 or good:
        return good,attempts,len(seen)
    inputs = [arg(i) for i in range(len(types))]
    leaves = [literal(x) for x in ATOMS] + inputs
    # Prefer possible participants which explain the part that contradicted memory.
    mismatch = [i for i,y in enumerate(sit.target) if old is None or not same(old.values[i],y)]
    def misses(t):
        return sum(not same(t.atom if t.name=="literal" else sit.rows[i][t.atom],sit.target[i])
                   for i in mismatch)
    leaves.sort(key=misses)
    # Retest rivals only after the previous answer stops explaining the facts.
    # This competes for the same cap as edits to the winner. Nothing measured
    # yesterday is assumed to be the desired answer on a new input.
    target = sit.output_kind
    streams = [iter(extensions(previous,leaves,types,target)),iter(local_changes(previous,leaves))]
    tested=[]
    for alt in sorted(others,key=lambda x:(x.size,x.identity))[:min(5,cap//6)]:
        if attempts>=cap or elapsed():break
        if alt.identity in seen:continue
        point=check(alt)
        errors=sum(not same(x,y) for x,y in zip(point.values,sit.target,strict=True)) if point else len(sit.rows)
        tested.append((errors,alt.size,alt.identity,alt))
    for errors,_,__,alt in sorted(tested):
        if not errors:continue
        streams.extend((iter(extensions(alt,leaves,types,target)),iter(local_changes(alt,leaves))))
    while streams and attempts < cap and not elapsed():
        active = []
        for generator in streams:
            if attempts >= cap:
                break
            for t in generator:
                if t.size > 64 or t.depth > 18 or not t.uses or t.identity in seen:
                    continue
                tag = output_type(t,types)
                if tag and target and tag != target:
                    continue
                if not tag and t.name in OPS:
                    continue
                check(t)
                active.append(generator)
                break
        streams = active
    return good,attempts,len(seen)


def preference(previous, current):
    """Bit-cost proxy for explaining a new behavior in terms of an earlier one."""
    if current.identity == previous.identity:
        return 2.0
    before = Counter(k.identity for k in previous.parts())
    after = Counter(k.identity for k in current.parts())
    loss = sum((before-after).values()) / previous.size
    extra = sum((after-before).values())
    return .52 * (1.-loss) - .29 * math.log2(1+extra)
