"""Post-result development check. Reuse unspent calls to try breaking consensus."""
from search import *
from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'foundation'))
from core import World,Node,Reject

def challenge(s,ask,limit=80):
    # Begin near rare outcomes. Choose neighbors from a snapshot before probing.
    total=sum(s.log.values())
    for x in sorted(s.log,key=lambda x:total if s.log[x] else len(s.log)-total):
        for i in range(8):
            z=x^(1<<i)
            if len(s.log)>=limit:return
            if z not in s.log:
                s.see(z,ask(z))
                if not s.candidates:return

def widen(log,ask,limit=160):
    s=Search()
    s.candidates={m:(0,0) for m in X if m.bit_count()==5}
    for m in s.candidates:
        if m not in F:F[m]=fibers(m)
    for x,y in log.items():s.see(x,y)
    while s.result()[0]=='open' and len(s.log)<limit:
        def score(x):
            bit=1<<x
            neg=sum(bool(a&bit) for a,b in s.candidates.values())
            pos=sum(bool(b&bit) for a,b in s.candidates.values())
            return 2*min(neg,pos)+len(s.candidates)-neg-pos
        z=max((x for x in X if x not in s.log),key=score)
        s.see(z,ask(z))
    return s

def view(t):
    if t is None:return ('leaf',None)
    return ('split',0,tuple((x,('leaf',bool(t>>x&1))) for x in X),('leaf',None))

if __name__=='__main__':
    examples=json.loads(Path('examples.json').read_text())
    for label,row in examples.items():
        if not label.startswith('sqlite '):continue
        ask=row['truth'].__getitem__
        _,s=run(ask,BASE)
        old=s.result()[1]
        assert list(map(list,s.log.items()))==row['log']
        challenge(s,ask)
        print(label,len(s.log),s.result()[0])
        if s.result()[0]!='refuted':continue
        z=next(reversed(s.log))
        assert old>>z&1 != ask(z)
        nodes=[Node('source',param='model'),Node('source',param='observed'),Node('view',(0,1))]
        init={0:view(old),1:z}
        w=World(nodes,init)
        print('contradiction at mask',z,'forecast',w.values[2],'observed',ask(z))
        w.commit(w.propose([(0,view(None))],f'contradiction {z} observed {ask(z)}'))
        assert w.values[2] is None
        new=widen(s.log,ask)
        t=new.result()[1]
        assert t is not None and all((t>>x&1)==ask(x) for x in X)
        w.commit(w.propose([(0,view(t))],'recovered with a larger bound'))
        assert w.values[2]==bool(ask(z))
        assert World.load(w.dump(),until=1).values[2] is None
        assert World.load(w.dump()).values==w.values
        try: World(nodes+[Node('gate',(2,))],{0:view(t),1:z})
        except Reject:pass
        else:raise AssertionError('model granted authority')
        print('recovered slots',essential(t),'total calls',len(new.log),'history and gate passed')
        Path('repair.json').write_text(json.dumps(dict(label=label,log=list(new.log.items()),history=json.loads(w.dump()))))
    # Re-run every point exception rather than inspecting just one example.
    statuses={}
    for j in X:
        ask=lambda x:int(x!=j)
        _,s=run(ask,BASE)
        challenge(s,ask)
        k=s.result()[0]
        statuses[k]=statuses.get(k,0)+1
    print('point stress after challenge',statuses)
