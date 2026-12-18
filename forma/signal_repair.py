"""Counterexample-first repair for the experimental signal session."""
from . import latent,latent_session as session,dynamics as d,agency
from .paths import key,require,sha


def revise(observe,source,prior,*,budget=144,actions=1600,seed=1):
    require(prior["source"]==source and latent.signed(prior)["digest"]==prior["digest"] and
            not prior.get("disputed") and prior.get("model"),"No trustworthy starting point")
    model=d.Dynamics.restore(prior["model"])
    known={d.word(x,3):d.effect(y) for x,y in prior["records"]}
    require(len(known)==len(prior["records"]),"Duplicate record")
    missing=[x for x,y in known.items() if model.forecast(x)!=y]
    require(missing,"No refutation to repair")
    reader=d.Instrument(3,observe,source,len(known)+budget)
    reader.responses=dict(known)
    # Withhold isolated successful evaluations from the prefix table only. All previous
    # observations, including these, still have veto power over a replacement.
    prefix={}
    for x in sorted(known,key=len):
        if not x or x[:-1] in prefix:prefix[x]=known[x]
    def checked(x):
        if x not in reader.responses and reader.events+len(x)>actions:raise d.Exhausted("Press allowance")
        return reader(x)
    for x in sorted(missing,key=len):
        for j in range(len(x)+1):
            t=x[:j]
            if t not in prefix:
                if reader.cost>=reader.budget or reader.events+len(t)>actions:break
                prefix[t]=checked(t)
    compact=latent.signed(dict(source=source,records=sorted(prefix.items(),key=lambda z:len(z[0])),
                        parent=prior["digest"],method="signal"))
    remaining=reader.budget-reader.cost
    if remaining>0 and reader.events<actions:
        update=latent.acquire(checked,source,0,seed,budget=remaining,actions=actions-reader.events,prior=compact)
    else:update=prior
    replacement=d.Dynamics.restore(update["model"]) if update.get("model") else None
    conflicts=sum(not replacement or replacement.forecast(x)!=y for x,y in reader.responses.items())
    return latent.signed(dict(update,records=reader.transcript()["observations"],conflicts=conflicts,
           added=reader.cost-len(known),steps=reader.events,parent=prior["digest"],
           original_errors=len(missing),archived=len(known)))


def repair(history,project,revision,observe,*,seed=1,budget=144,actions=1600,checks=24):
    require(24<=checks<=512,"Invalid review")
    engine,build,scope=session.scope(project,revision)
    book=history.recall(project,"dynamics",{})
    old=book[scope]["packet"]
    k=revise(observe,scope,old,budget=budget,actions=actions,seed=seed)
    data={tuple(x):y for x,y in k["records"]}
    model=d.Dynamics.restore(k["model"]) if k["model"] else None
    review=[]
    person=agency.Character(old["person"])
    if model and not k["conflicts"]:
        for x in d.judge_paths(3,checks,excluded=data,seed=int(key([seed,k["digest"]])[:12],16)):
            y=d.effect(observe(x))
            require(y<4,"Unexpected response")
            guess=model.forecast(x)
            data[x]=y
            review.append([x,guess,y])
            person.feel(agency.Experience(1.,float(guess!=y),.5,1.,1.,float(guess==y)))
    errors=sum(not model or model.forecast(x)!=y for x,y in data.items())
    updated=latent.signed(dict(k,diagnostics=k.get("probes",[]),probes=review,
                   records=list(data.items()),conflicts=errors,person=person.memory()))
    report=dict(added=k["added"],steps=k["steps"],review=len(review),review_steps=sum(len(x) for x,_,_ in review),
                preserved=k["archived"],conflicts=errors,before=old["digest"],after=updated["digest"])
    episode=history.begin(project,engine,"Investigate refuted forecasts",build,
                      dict(interface=scope,refiner=sha(__file__)),dict(budget=budget,actions=actions,checks=checks))
    book[scope]=dict(packet=updated,last=episode,agenda=[] if not errors else book[scope]["agenda"])
    for stage,detail in (("observe",dict(prior=old["digest"])),("interpret",dict(scope=scope)),
          ("focus",dict(errors=k["original_errors"])),("imagine",dict(commitment=k["digest"])),
          ("check",dict(review=review)),("decide",dict(eligible_for_replay=bool(not errors and review))),
          ("remember",report),("reflect",dict(surprise=person["surprise"])),("finish",dict(external_changes=0))):
        history.step(history.tip,stage,detail,memory=dict(dynamics=book) if stage=="remember" else None)
    return report
