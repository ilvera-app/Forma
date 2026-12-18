"""Simulation and formal counterexamples. Targets are visible only to the fixture and post-hoc grader."""
from recover import recover,bits
from pathlib import Path
from collections import Counter
import sys,itertools,math,json,hashlib
D=Path(__file__).resolve().parent
I=D.parent
sys.path.insert(0,str(I/'linked'))
sys.path.insert(0,str(I/'assurance'))
from recount import audit,label_names
from constraints import ACTIONS

def simulator(target):
    p,n=target
    assert not p&n
    return lambda x: (x&p)==p and not x&n

def possible(width):
    for seq in itertools.product((0,1,2),repeat=width):
        yield tuple(sum(1<<j for j,z in enumerate(seq) if z==s) for s in (1,2))

def check():
    stats=Counter()
    for width in range(1,6):
        options=list(possible(width))
        for target in options:
            for initial in options:
                result=recover(width,*initial,simulator(target))
                assert result['permission'] is None
                if result['estimate'] is None:stats['unresolved']+=1
                else:
                    assert result['estimate']==target
                    stats['exact']+=1
                if initial==target:
                    assert result['estimate']==target and result['checks']<=sum(x.bit_count() for x in target)+2
                    stats['bound_checked']+=1
    # With no answer, no recovery. One wrong answer can conceal a veto.
    assert recover(3,0,0,lambda _:None)['estimate'] is None
    liar=simulator((0,1))
    false=recover(3,0,0,lambda x:True if x==7 else liar(x))
    assert false['estimate']==(0,0)
    # Both singletons are prohibited by an equality requirement, but flipping both is accepted.
    joint=lambda x:x in (0,3)
    bad=recover(2,0,0,joint)
    assert bad['estimate']==(0,0) and not joint(1)
    return dict(finite=stats,unavailable='withheld',one_wrong_reply=false,outside_class=bad)

def encode(labels,space):
    p=n=0
    for z in labels:
        b=1<<space.index(z.replace('!',''))
        if '!' in z:n|=b
        else:p|=b
    return p,n

def summary(rows):
    costs=sorted(r['checks'] for r in rows)
    def percentile(q):return costs[math.ceil(q*len(rows))-1]
    return dict(n=len(rows),exact=sum(r['exact'] for r in rows),wrong=sum(r['wrong'] for r in rows),
                unresolved=sum(r['estimate'] is None for r in rows),total=sum(costs),
                median=percentile(.5),p95=percentile(.95),worst=max(costs),
                within_four=sum(r['exact'] and r['checks']<=4 for r in rows),
                within_twelve=sum(r['exact'] and r['checks']<=12 for r in rows))
def run():
    assert __debug__
    _,rows=audit()
    panels={'all':[], 'absent':[], 'unanimous_wrong':[], 'right':[], 'wrong':[]}
    details=[]
    for j,((names,f,t,labels),row) in enumerate(zip(label_names(),rows,strict=True)):
        assert labels==row['target'] and t==row['text']
        space=[str(i)+action for i in range(len(names)) for action in ACTIONS]
        target=encode(labels,space)
        candidates=[encode(edges,space) for edges in row['interpretations']]
        previous,_,primary=candidates
        panels['all'].append(j)
        if target not in candidates:panels['absent'].append(j)
        if len(set(candidates))==1 and target!=primary:panels['unanimous_wrong'].append(j)
        panels['right' if target==primary else 'wrong'].append(j)
        observations={}
        for tag,policy,hint in [('revised','guided',primary),('old','guided',previous),
                    ('split','split',(0,0)),('scan','scan',primary),('anchor','anchor',primary)]:
            result=recover(len(space),*hint,simulator(target),mode=policy)
            result['exact']=result['estimate']==target
            result['wrong']=result['estimate'] is not None and result['estimate']!=target
            assert not result['wrong']
            if target==hint and tag in ('old','revised'):
                assert result['checks']<=sum(x.bit_count() for x in hint)+2
            for budget in (4,12):
                limited=recover(len(space),*hint,simulator(target),budget=budget,mode=policy)
                assert limited['checks']<=budget
                assert limited['estimate']==(result['estimate'] if result['checks']<=budget else None)
            observations[tag]=result
        details.append(dict(index=j,slots=len(space),results=observations))
    assert [len(g) for g in panels.values()]==[552,30,16,481,71]
    results={name:{k:summary([details[i]['results'][k] for i in indices]) for k in details[0]['results']}
             for name,indices in panels.items()}
    files=['protocol.md','recover.py','evaluate.py','../linked/quality.json','../linked/recount.json']
    return dict(summary=results,limits=check(),judgments='supplied simulation',permission=None,release=False,
        provenance={p:hashlib.sha256((D/p).read_bytes()).hexdigest() for p in files}),details

if __name__=='__main__':
    report,details=run()
    for name,p in [('results',report),('traces',details)]:
        path=D/(name+'.json')
        text=json.dumps(p,indent=2 if name=='results' else None)
        if path.exists():assert path.read_text()==text
        else:path.write_text(text)
    print(report['summary']['all'])
    print(report['limits'])
