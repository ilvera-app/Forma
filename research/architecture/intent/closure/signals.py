"""Only the experimental harness knows the hidden cause. Count probe calls, including wasted ones."""
import random
from collections import Counter

def investigate(table,rivals,probe,mode):
    live=list(range(len(table)))
    available=list(range(len(table[0])))
    trace=[]
    for _ in range(4):
        if len(live)==1 and mode!='without satisfaction':break
        def rank(k):
            n=sum(table[h][k] for h in live)
            gain=2*n*(len(live)-n)/len(live)
            split=all(h in live for h in rivals) and table[rivals[0]][k]!=table[rivals[1]][k]
            if mode=='random':return 0
            return (0 if mode=='without curiosity' else gain)+(.26*split if mode not in ('without doubt','greedy') else 0)
        chosen=max(available,key=rank)
        available.remove(chosen)
        value=probe(chosen)
        if value not in (0,1):return None,trace
        live=[h for h in live if table[h][chosen]==value]
        trace.append(dict(check=chosen,value=value,remaining=live))
        if not live:break
    return (live[0] if len(live)==1 else None),trace

def trial():
    rng=random.Random(411097)
    modes=['full','without curiosity','without doubt','without satisfaction','random','greedy']
    costs={k:Counter(correct=0,unresolved=0,wrong=0,calls=0) for k in modes}
    log=[]
    for case in range(120):
        # Column order and probabilities are randomized once per case, shared by every policy.
        rates=[rng.uniform(.08,.92) for _ in range(12)]
        table=[[int(rng.random()<p) for p in rates] for _ in range(8)]
        rivals=rng.sample(range(8),2)
        truth=rng.randrange(8)
        row=dict(index=case,table=table,rivals=rivals,outcomes={})
        for mode in modes:
            guess,trace=investigate(table,rivals,lambda col:table[truth][col],mode)
            c=costs[mode]
            c['calls']+=len(trace)
            c['unresolved' if guess is None else 'correct' if guess==truth else 'wrong']+=1
            row['outcomes'][mode]=dict(guess=guess,trace=trace)
            if guess is not None:
                assert trace and trace[-1]['remaining']==[guess]
        row['truth']=truth
        log.append(row)
    assert all(c['wrong']==0 and c['calls']<=480 for c in costs.values())
    full=costs['full']
    keep={}
    for signal in ('curiosity','doubt','satisfaction'):
        control=costs['without '+signal]
        keep[signal]=bool(full['correct']>=control['correct'] and
            (10*full['correct']>=11*control['correct'] or 10*full['calls']<=9*control['calls']))
    return dict(counts=costs,keep=keep),log
