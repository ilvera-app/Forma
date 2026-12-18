"""Independent observations over a project. Reuse an answer only at an identical boundary."""
from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
import doctest
import json
import time

from . import lab,contracts,targets
from .paths import canonical,digest,key,require,sha

UNCERTAIN = {"NameError", "ModuleNotFoundError", "ImportError", "AttributeError",
             "MemoryError", "RecursionError", "SystemExit", "KeyboardInterrupt",
             "_Over", "NotImplementedError"}


def observer():
    from .restart import platform
    return key([platform(),sha(targets.__file__),sha(contracts.__file__),sha(lab.__file__),sha(__file__)])


def inspect_one(job):
    """The tuple/list boundary is a JSON sequence. Exceptions are reported explicitly."""
    calls=[args for args,y in job.examples]
    wanted=[v for args,v in job.examples]
    (reply,),cost=lab.execute([job.unit.source],job.unit.name,calls,mode="exact")
    return assess(job,reply,cost)


def example_compatibility(job,reply,positions):
    """Keep strict value differences visible even where the example runner accepts them."""
    kinds={o["kind"] for o in job.origins}
    if not positions or not kinds or not kinds <= {"doctest","assert","assertEqual"}:
        return False
    for i in positions:
        expected=job.examples[i][1]
        actual=reply.results[i]["value"]
        if type(actual)is not bool or type(expected)is not int or expected not in (0,1):
            return False
        if actual!=expected:
            return False
        if "doctest" in kinds and not doctest.OutputChecker().check_output(repr(expected)+"\n",repr(actual)+"\n",0):
            return False
    return True


def assess(job,reply,cost):
    calls=[args for args,y in job.examples]
    wanted=[v for args,v in job.examples]
    require(reply.source==job.unit.identity and reply.origin["mode"]in ("exact","group") and
            key(calls)==key(reply.calls),"Unbound observation")
    passed=reply.flags(wanted)
    errors=[]
    wrong=[]
    if len(reply.results)==len(wanted):
        for i,v in enumerate(reply.results):
            if not v["ran"]:
                errors.append(dict(row=i,error=v["error"]))
            elif not passed[i]:
                wrong.append(i)
    state=("agree" if reply.matched(wanted) else
           "type difference" if not errors and example_compatibility(job,reply,wrong) else "different" if wrong else
           "raised" if errors and not any(v["error"] in UNCERTAIN for v in errors) else "unknown")
    first=wrong[0] if wrong else errors[0]["row"] if errors else None
    witness=None if first is None else dict(row=first,inputs=calls[first],expected=wanted[first],
            observed=reply.results[first]["value"],error=reply.results[first]["error"])
    return dict(subject=job.address,claim=job.claim,source=job.unit.identity,state=state,correct=sum(passed),
                requested=len(wanted),observed=len(reply.results),errors=errors,disagreements=wrong,
                example=witness,reading=reply.summary(),cost=cost)


@dataclass
class Report:
    scope: str
    revision: str
    records: dict
    observers: str
    performance: dict

    def digest(self):
        return key([self.scope,self.revision,self.observers,self.records])

    def summary(self):
        cases=list(self.records.values())
        return dict(project=self.scope,revision=self.revision,digest=self.digest(),reader=self.observers,
             states=dict(Counter(t["state"] for t in cases)),observations=sum(q["observed"]for q in cases),
             total=sum(q["requested"]for q in cases),agreed=sum(q["correct"] for q in cases),
             reported_errors=sum(len(q["errors"]) for q in cases),disagreed=sum(len(q["disagreements"]) for q in cases),
             performance=self.performance)


class Readings:
    """The surrounding project is never mounted. Invalidation concerns the exact isolated slice.

    Cache only complete successes. Recheck failures before revising a file. The
    address includes scope, dependencies, all example values and owners. A change
    elsewhere in the project cannot change this isolated sequence of bytes.
    """
    def __init__(self):
        self.tool=observer()
        self.seen={}
        self.audience=None

    def bind(self,scope,fresh=False):
        if self.audience!=scope or fresh:self.seen.clear()
        if self.audience is not None:
            current=observer()
            if current!=self.tool:
                self.tool=current
                self.seen.clear()
        self.audience=scope

    def scan(self,collection,*,select=None,deadline=None,notify=None,force=(),size=20):
        owner=collection.project.name
        started=time.monotonic()
        cost=Counter()
        records={}
        require(1<=size<=48,"Invalid observation cap")

        def consume(chunk):
            batch=[(job.unit.source,job.unit.name,[x for x,y in job.examples]) for _,_,job in chunk]
            replies,bill=lab.group(batch,size)
            cost.update(fuel=bill["fuel"],invoked=len(batch),batches=bill["batches"])
            for index,(ident,idx,job)in enumerate(chunk):
                reply=replies[index]
                info=dict(fuel=0,shared_budget=bill["receipt"])
                seen=assess(job,reply,info)
                if seen["state"]!="agree" or ident in force:
                    # An isolated reply is required for every disagreement or selected change.
                    exact=inspect_one(job)
                    cost.update(rechecked=1,fuel=exact["cost"]["fuel"])
                    if seen["observed"] and key(reply.results)!=key(exact["reading"]["observed"]):
                        exact.update(state="conflict",alternate=seen,example=None)
                    seen=exact
                records[ident]=seen
                if seen["state"]=="agree":
                    payload=canonical(seen)
                    self.seen[idx]=(payload,digest(payload))

        group=[]
        for ident,job in collection.contracts.items():
            if select is not None and ident not in select:continue
            if deadline and time.monotonic()>=deadline:
                cost["omitted"]+=1
                continue
            idx=key([owner,job.claim,self.tool])
            if idx in self.seen and ident not in force:
                payload,expected=self.seen[idx]
                require(digest(payload)==expected,"Observation cache corrupted")
                answer=json.loads(payload)
                require(answer["claim"]==job.claim and answer["source"]==job.unit.identity and
                        answer["state"]=="agree","Inconsistent prior observation")
                cost["reused"]+=1
                records[ident]=answer
            else:
                group.append((ident,idx,job))
                if len(group)>=size:
                    consume(group)
                    group.clear()
                    if notify:notify(len(records),round(time.monotonic()-started,2))
        if group:consume(group)
        cost["seconds"]=round(time.monotonic()-started,4)
        return Report(owner,collection.project.revision,records,self.tool,dict(cost))
