import sys,json,random,statistics
from pathlib import Path
from collections import Counter,defaultdict
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent))
from tracker import Tracker
r=random.Random(44132)
stats=defaultdict(Counter)
random_counts=[Counter() for _ in range(50)]
examples={}
for n,(alphabet,init,entries) in enumerate(json.loads((here/'traces.json').read_text())):
    initial={int(k):tuple(v) for k,v in init.items()}
    steps=[]
    last=initial
    for seq,op,page,token,truth,writer,early in entries:
        truth={int(k):tuple(v) for k,v in truth.items()}
        page=list(map(tuple,page))
        assert Counter(page)==Counter(truth.values())
        # Independently enumerate all possible single writers against the prior verified state.
        changed=[k for k in last if last[k]!=truth[k]]
        assert changed in ([],[writer])
        if changed:
            candidates=[]
            for k in last:
                alt=last.copy()
                alt[k]=truth[writer]
                if Counter(alt.values())==Counter(page):candidates.append(k)
            assert writer in candidates
            assert (len(candidates)>1)==(token is not None)
            typ='split' if len(candidates)>1 else 'unique'
            examples.setdefault(typ,dict(scene=n,step=seq,previous=last,current=truth,possible_writers=candidates,extra_token=token))
        else:
            typ='unchanged'
            assert token is None
        assert early==(len(set(last.values()))<len(last))
        if token is not None:assert token==writer
        steps.append((seq,op,page,truth,writer,token,early,typ))
        last=truth
    budget=sum(x[5]!=None for x in steps)
    def replay(policy,chosen=None):
        t=Tracker(initial)
        c=Counter()
        for seq,op,page,truth,writer,token,early,typ in steps:
            read={'always':True,'early':early,'never':False,'split':token is not None,'random':chosen is not None and seq in chosen}[policy]
            t.observe(seq,op,page,writer if read else None)
            c['tokens']+=int(read)
            c[typ]+=1
            assert t.state is not None and set(t.state)==set(truth)
            for k,v in truth.items():
                s=t.state[k]
                assert v in s
                c['correct' if len(s)==1 else 'open']+=1
            c['whole']+=int(all(len(s)==1 for s in t.state.values()))
        return c
    for name in ['always','early','never','split']:
        c=replay(name)
        stats[name,alphabet].update(c)
        stats[name,'all'].update(c)
    for i in range(50):
        c=replay('random',set(r.sample(range(1,41),budget)))
        assert c['tokens']==budget
        random_counts[i].update(c)
        stats['random',alphabet].update(c)
for k,c in stats.items():
    if k[0]=='random':print(k,'average', {field:c[field]/50 for field in ['tokens','correct','open','whole']})
    else:print(k,dict(c))
for field in ['tokens','correct','open','whole']:
    x=[c[field] for c in random_counts]
    print('random',field,min(x),statistics.mean(x),max(x))
s=stats['split','all']
assert s['whole']==stats['always','all']['whole']==640
print('target',s['tokens']<320 and s['correct']>max(c['correct'] for c in random_counts))
(here/'examples.json').write_text(json.dumps(examples,indent=1))
