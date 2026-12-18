"""Shared interface for active learning, replay, diagnostics and planning over learned dynamics."""
from . import agency,dynamics as d,influence,relational
from .paths import key,require


def digest_packet(packet):
    payload={k:v for k,v in packet.items() if k!="digest"}
    return dict(payload,digest=key(payload))


def assess(packet):
    """Stop only after a stable predictive interval. This is a heuristic, not a proof."""
    require(digest_packet(packet)["digest"]==packet["digest"],"Altered packet")
    if "fields" in packet:
        unresolved=sum(len(f["uncertain"]) for f in packet["fields"])
        forecasts=packet["events"]
        misses=sum(v[2]!=v[3] for v in forecasts[-24:])
        stable=len(forecasts)>=24 and not misses and not unresolved
    else:
        forecasts=packet["probes"]
        unresolved=packet["conflicts"]
        misses=sum(v[1]!=v[2] for v in forecasts[-24:])
        stable=packet["model"] is not None and not unresolved and not misses and len(forecasts)>=24
    return dict(stable=bool(stable and not packet.get("disputed")),unresolved=unresolved,
                recent_errors=misses,probes=min(24,len(forecasts)))


def study(observe,source,seed,goal,*,bits=8,width=3,cap=288,prior=None,mode="live",adaptive=True):
    """Restore a checkpoint and keep investigating until forecasts settle or the cap is reached."""
    require(cap>=0,"Negative budget")
    log=[]
    spent=0
    k=prior
    while spent<cap:
        take=min(cap-spent,96 if k is None else 24)
        k=influence.acquire(observe,source,bits,width,take,seed+spent,goal,mode=mode,prior=k)
        spent+=len(k["events"])
        report=assess(k)
        log.append(dict(added=spent,digest=k["digest"],**report))
        if (adaptive and report["stable"]) or len(k["events"])<take:break
    require(k and k["source"]==source,"No compatible knowledge")
    return k,log


def forecast(packet,source,start,mask,value,*,limit=5,strict=True):
    """A common proposal for observed and hidden state. Never counts as checked evidence."""
    require(packet["source"]==source,"Another source")
    confidence=assess(packet)
    if packet.get("disputed") or packet.get("conflicts") or (strict and not confidence["stable"]):
        return None
    if "fields" in packet:
        m=influence.restore(packet,source)
        q=start
    else:
        if not packet["model"]:return None
        m=d.Dynamics.restore(packet["model"])
        q=m.advance(d.word(start,m.width))
    route=influence.plan(m,q,mask,value,limit)
    if route is None:return None
    route["effects"]=[m.output[q]]+[m.output[next_q] for _,next_q in route["steps"]]
    return route
