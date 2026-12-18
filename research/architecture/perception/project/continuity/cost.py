from verify import *
from learn import *
from time import perf_counter_ns
from statistics import median
import tracemalloc,random
from memory import index
import base64

init,ops=json.loads((D/'intent.json').read_text())
state={int(k):tuple(v) for k,v in init.items()}
tests=[]
policy=json.loads((D/'model.json').read_text())['policy']
db=sqlite3.connect((D/'posts.db').as_uri()+'?mode=ro',uri=True)
for n,(_,key,t,b) in enumerate(ops,1):
    after=state|{key:(t,b)}
    page=sorted(after.values())
    tests.append((n,state,page,after))
    state=after
def check(name):
    if name=='batch':
        rows=db.execute('select seq,ident,nt,nb from journal order by seq')
        state=tests[0][1]
        for (seq,k,t,b),(n,_,_,expected) in zip(rows,tests,strict=True):
            state=state|{k:(t,b)}
            assert n==seq and state==expected
        return
    for n,state,page,expected in tests:
        if name=='learned':
            use=predict(policy,features(state.values(),page))
        elif name=='previous':
            a,b=Counter(state.values()),Counter(page)
            use=any(a[v]>1 for v in a-b)
        else:use=True
        if name=='direct':
            k,t,b=db.execute('select ident,nt,nb from journal where seq=?',(n,)).fetchone()
            answer=[state|{k:(t,b)}]
        else:
            token=db.execute('select ident from journal where seq=?',(n,)).fetchone()[0] if use else None
            answer=possibilities(state,page,token)
        assert answer==[expected]
rng=random.Random(313)
samples={k:[] for k in ['batch','direct','always','previous','learned']}
for _ in range(7):
    for name in rng.sample(list(samples),4):
        t=perf_counter_ns()
        check(name)
        samples[name].append((perf_counter_ns()-t)/1e6)
for name,s in samples.items():print(name,'ms per 280 edits median',round(median(s),2),'max',round(max(s),2))
mem=json.loads((D/'memory.json').read_text())
cache={}
tracemalloc.start()
for rev in mem['revs']:
    data={k:base64.b64decode(mem['blobs'][h]) for k,h in rev['mapping'].items()}
    idx=index(data,cache)
    assert idx==index(data,{})
print('Python peak bytes for reconstruction, warm and full index validation',tracemalloc.get_traced_memory()[1])
db.close()
