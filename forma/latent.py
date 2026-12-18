"""A common observation ledger supports competing models of partially observed behavior."""
from . import aliases,coordinates,dynamics as d,hidden_signal
from .paths import key,require


def signed(data):
    payload={k:v for k,v in data.items() if k!="digest"}
    return dict(payload,digest=key(payload))


def acquire(observe,source,preference,seed,*,budget=384,actions=2000,prior=None,report_first=None):
    """Reuse the same evidence if the two-memory theory fails. Charge every new observation."""
    require(type(budget) is int and budget>0 and type(actions) is int and actions>=0,"Invalid limits")
    if prior:
        require(prior["source"]==source and signed(prior)["digest"]==prior["digest"]
                 and not prior.get("disputed"),"Unusable memory")
    old=prior.get("records",[]) if prior else []
    previous=len(old)
    def checked(x):
        if raw.events+len(x)>actions:raise coordinates.StopActions
        y=d.effect(observe(x))
        require(y<4,"Invalid response")
        return y
    raw=d.Instrument(3,checked,source,previous+budget)
    raw.responses={d.word(x,3):d.effect(y) for x,y in old}
    require(raw.cost==previous,"Non-unique prior")
    def packet(mode):
        return signed(dict(mode=mode,source=source,records=raw.transcript()["observations"]))
    def finish(k,method,trial=None):
        require(k["records"]==raw.transcript()["observations"],"Observation accounting error")
        return signed(dict(k,method=method,added=raw.cost-previous,steps=raw.events,
            first=trial,parent=prior.get("digest") if prior else None))
    # A replay can include a long counterexample with missing prefixes. Never invent them.
    by_length=sorted(raw.responses,key=len)
    if prior and prior.get("method")!="aliases":
        try:
            for x in by_length:
                for j in range(len(x)):raw(x[:j])
        except (d.Exhausted,coordinates.StopActions):pass
    closed=all(not x or x[:-1] in raw.responses for x in raw.responses)
    first=None
    if closed and raw.cost<raw.budget and (not prior or prior.get("method")!="aliases"):
        k=hidden_signal.acquire(raw,source,preference,seed,budget=raw.budget-raw.cost,
              actions=actions-raw.events,prior=packet("signal"))
        k=finish(k,"signal")
        if report_first:report_first(k)
        if not k["conflicts"] and k["model"]:return k
        if raw.cost>=raw.budget or raw.events>=actions:return k
        first=dict(queries=k["added"],actions=k["steps"],conflicts=k["conflicts"],
                   timeouts=k["timeouts"],receipt=k["digest"])
    if raw.cost>=raw.budget or raw.events>=actions:
        return finish(dict(records=raw.transcript()["observations"],source=source,model=None,
                      conflicts=raw.cost,mode="joint"),"aliases",first)
    k=aliases.acquire(raw,source,preference,seed,budget=raw.budget-raw.cost,
                 actions=actions-raw.events,mode="joint",prior=packet("joint"))
    return finish(k,"aliases",first)
