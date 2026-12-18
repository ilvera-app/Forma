from pathlib import Path
import json,time,sys,hashlib
from fixtures import cases,mask,simulated,jinja
from search import discover,bits
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent))
from probe import infer

def trial(name,n,edges,limit,linear):
    actual=jinja() if name=='710' else simulated(edges)
    seen=0
    def ask(off):
        nonlocal seen
        seen+=1
        if name=='missing' and seen==3:return None
        if name=='repair' and off & 1:return False
        return actual(off)
    start=time.perf_counter()
    r=discover(n,ask,limit,linear=linear,monotone=name!='repair')
    r.update(seconds=round(time.perf_counter()-start,5),name=name,n=n,budget=limit,linear=linear)
    assert seen==r['calls']<=limit
    found={mask(c) for c in r['causes']}
    gold={e for e in edges if not any(x!=e and x&e==x for x in edges)}
    r.update(exact=found==gold,correct=found<=gold,expected=len(gold))
    checks=0
    for c in found:
        assert actual(c)
        checks+=1
        for bit in bits(c):
            assert not actual(c^bit)
            checks+=1
    r['validation_calls']=checks
    if n==16:
        prediction=simulated(found)
        r['mismatches']=sum(prediction(m)!=actual(m) for m in range(1<<n))
    if name=='repair':
        assert ask(1<<2) and not ask((1<<2)|1)
    return r

def main():
    assert __debug__ and hashlib.sha256((D/'protocol.md').read_bytes()).hexdigest().upper()==(D/'frozen.sha256').read_text().strip()
    rows=[]
    for name,n,edges,limit in cases():
        stress=name in ('810','811','812','repair','missing')
        if name=='original':
            old=infer(n,lambda g:not simulated(edges)(mask(g)),limit)
            print('previous',old['required'],old['unknown'])
        for linear in ([False] if stress else [False,True]):
            r=trial(name,n,edges,limit,linear)
            r['stress']=stress
            rows.append(r)
            print(name,'linear' if linear else 'block',len(r['causes']),r['expected'],r['calls'],r['validation_calls'],r['stop'],r['seconds'],flush=True)
    (D/'runs.json').write_text(json.dumps(rows))
    for r in rows:
        assert r['correct'] and (not r['complete'] or r['exact'])
        if not r['linear'] and not r['stress']:
            assert r['exact'] and r['complete'] and not r.get('mismatches',0)
        if r['name'] in ('810','812','missing','repair'):assert not r['complete']
    print('Ordinary gates passed. No false closure on stress fixtures.')
if __name__=='__main__':main()
