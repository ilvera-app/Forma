"""Permutation stress test of noninterference. Same practice set, no new independent labels."""
from discovery.consequence_fit import *
from concurrent.futures import ProcessPoolExecutor
from discovery.delta_memory import Protected
def trial(seed):
    train,held=episodes()
    rng=np.random.default_rng(seed)
    rng.shuffle(train)
    result={}
    for mode in ["plain","protected"]:
        model=Protected()
        seen=[]
        prior=set()
        held_prior=set()
        stats=[]
        for i in range(0,len(train),24):
            subset=train[i:i+24]
            seen.extend(subset)
            for x,y in subset:model.observe(x,y)
            model.consolidate(mode=="protected")
            wins=set(np.flatnonzero(assess(model,seen)))
            new=set(np.flatnonzero(assess(model,held)))
            if mode=="protected":
                for j in sorted(wins-prior):model.protect(*seen[j])
            stats.append(dict(n=len(seen),first=len(wins),lost=len(prior-wins),hold=len(new),lost_hold=len(held_prior-new)))
            prior=wins
            held_prior=new
        result[mode]=stats
    return result
if __name__=="__main__":
    with ProcessPoolExecutor(3)as pool:trials=list(pool.map(trial,range(40,64)))
    summary={}
    for mode in ["plain","protected"]:
        summary[mode]=dict(training_loss_events=sum(r["lost"]for t in trials for r in t[mode]),
            unseen_loss_events=sum(r["lost_hold"]for t in trials for r in t[mode]),
            final_mean=float(np.mean([t[mode][-1]["hold"]for t in trials])),
            final_train=float(np.mean([t[mode][-1]["first"]for t in trials])))
    print(summary)
    seal(D/"stress-v2.json",dict(summary=summary,trials=trials))
