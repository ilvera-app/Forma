"""Privileged, post-prediction oracle for the controlled retry adapter only.

This checker does not teach the learner. The finite abstraction is a supplied
mathematical model of the SQL actions. We independently exercise the writer
and reader for every reachable transition of that bounded model as a check
on the abstraction. See studies/CONSEQUENCES.md for the limit of the claim.
"""
from __future__ import annotations

from collections import deque
from .dynamics import Dynamics
from .paths import key,require,sha
from .workload import (SEND,READ,QUEUE,LOCAL,CANCEL,MISSED,SILENT,FLUSH,ACTIONS,MESSAGES,
                       EMPTY,ONE,MANY,SAVED,PENDING,DROPPED,IDLE,VERSIONS)


def step(state,a,cap):
    local,shared,visible=state
    plus=min(local+1,cap)
    if a==SEND:return plus,plus,SAVED
    if a==SILENT:return plus,plus,DROPPED
    if a==MISSED:return local,shared,DROPPED
    if a==QUEUE:return plus,shared,PENDING
    if a==LOCAL:return local,shared,local
    if a==READ:return local,shared,shared
    if a==CANCEL:return shared,shared,IDLE
    if a==FLUSH:return local,local,local
    raise ValueError("Invalid input")


def close(version,run,model):
    require(version in VERSIONS,"No matching semantics")
    cap=2 if version=="ordinary"else 1
    def native(word):
        measurement=run(word,details=True)
        return (min(2,measurement["local"]),min(2,measurement["committed"]),
                MESSAGES.index(measurement["visible"]))
    start=(EMPTY,EMPTY,IDLE)
    seen={start:0}
    todo=deque([(start,())])
    values=[]
    edges=[]
    replay=[]
    discrepancy=None if native(())==start else dict(start=start,observed=native(()))
    while todo:
        s,past=todo.popleft()
        values.append(s[2])
        row=[]
        for a in range(len(ACTIONS)):
            expected=step(s,a,cap)
            trace=past+(a,)
            observed=native(trace)
            replay.append((trace,expected,observed))
            if expected!=observed and not discrepancy:
                discrepancy=dict(sequence=trace,expected=expected,observed=observed)
            if expected not in seen:
                seen[expected]=len(seen)
                todo.append((expected,trace))
            row.append(seen[expected])
        edges.append(tuple(row))
    reference=Dynamics(tuple(values),tuple(edges))
    witness=model.difference(reference)
    counterexample=None
    if witness is not None:
        counterexample=dict(events=witness,forecast=model.forecast(witness),specification=reference.forecast(witness),
                            native=run(witness))
    return dict(model=model.identity,source=version,oracle=sha(__file__),specification=reference.identity,
                abstract_states=len(values),native_edges=len(replay),native_digest=key(replay),
                implementation_conflict=discrepancy,witness=counterexample,
                agrees=witness is None and discrepancy is None,
                scope="All event strings under the supplied clipped counter semantics. One native path per abstract edge. No crash, timing or concurrent-writer claim.")
