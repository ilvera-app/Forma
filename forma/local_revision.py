"""A local counterfactual repair. A first mismatch must have traversed at least one changed edge."""
from . import analogical,coordinates,latent,aliases,dynamics as d,certified
from .paths import require


def alternatives(m,x,evidence):
    q=0
    visited=set()
    for a in x:
        visited.add((q,a))
        q=m.transitions[q][a]
    for q,a in sorted(visited):
        for r in range(len(m)):
            if r==m.transitions[q][a]:continue
            def output(p):
                s=0
                for b in p:
                    s=r if s==q and b==a else m.transitions[s][b]
                return m.output[s]
            if output(x)!=evidence[x]:continue
            if any(output(p)!=y for p,y in evidence.items()):continue
            t=list(m.transitions)
            row=list(t[q])
            row[a]=r
            t[q]=tuple(row)
            yield d.Dynamics(m.output,tuple(t))


def acquire(observe,source,preference,seed,*,budget=384,actions=2000):
    def checked(x):
        if raw.events+len(x)>actions:raise coordinates.StopActions
        y=d.effect(observe(x))
        require(y<4,"Unknown display")
        return y
    raw=d.Instrument(3,checked,source,budget)
    prior=analogical.identify(raw)
    model=None
    strategy="new"
    count=0
    if prior:
        def contrast(m):
            # Seek a witness at every predicted edge and after action compositions.
            todo=[x+(a,) for x in m.access.values()for a in range(3)]
            todo+=d.judge_paths(3,40,excluded=raw.responses,seed=seed,shortest=7,longest=13)
            return next((x for x in todo if raw(x)!=m.forecast(x)),None)
        try:
            failure=contrast(prior)
            if failure is None:
                model=prior
                strategy="recall"
            else:
                strategy="refuted"
                choices=list(alternatives(prior,failure,raw.responses))
                count=len(choices)
                while len(choices)>1:
                    probe=choices[0].difference(choices[-1])
                    if probe is None:
                        choices.pop()
                        continue
                    v=raw(probe)
                    choices=[c for c in choices if c.forecast(probe)==v]
                if choices and contrast(choices[0]) is None:
                    model=choices[0]
                    strategy="repair"
        except (d.Exhausted,coordinates.StopActions):pass
    if model is None:
        if prior is None:
            model,_,_=certified.run(raw,seed,"guard")
        if not model or any(model.forecast(x)!=y for x,y in raw.responses.items()):
            fallback=aliases.Aliases(raw)
            try:fallback.investigate(seed)
            except (d.Exhausted,coordinates.StopActions):pass
            model=fallback.model
    bad=sum(not model or model.forecast(x)!=y for x,y in raw.responses.items())
    return latent.signed(dict(source=source,mode="edit",match=bool(prior),method=strategy,
        added=raw.cost,steps=raw.events,model=model.pack() if model else None,
        records=raw.transcript()["observations"],candidates=count,conflicts=bad))
