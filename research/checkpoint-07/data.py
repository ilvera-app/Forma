from pathlib import Path
import sys,json,time,random
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent/'checkpoint-06'))
from loop import *
from software import features,groups,GroupKFold
from functools import lru_cache
from collections import Counter
import pickle
def load(p):return [json.loads(l) for l in p.read_text().splitlines()]
def key(r):return r['id'],r['site'],r['key']
def cases(r,used,offset=0):
    return [(c['ctx'][0],c['ctx'][1],v,y!=c['y'],c['i']+offset) for c in r['calls'] for v,y in zip(r['pool'],c['ys']) if v not in used and v!=c['ctx'][1] and y is not None]
@lru_cache(maxsize=9000)
def chars(z):
    f=np.zeros(32)
    for ch in z[1:]:f[ord(ch)%32]+=1
    return f/max(np.linalg.norm(f),1)
@lru_cache(maxsize=12000)
def common(x,u,v):return features(x,u,v)
def encode(rows):
    a=np.array([common(x,u,v) for x,u,v,_,_ in rows])
    z=np.array([[chars(x),chars(u),chars(v)] for x,u,v,_,_ in rows],np.float32).reshape(len(a),96)
    return a,z,np.array([b for x,u,v,b,i in rows],float),np.array([i for x,u,v,b,i in rows],int),np.array([hashid for hashid in ids(rows)])
def ids(rows):
    idx={}
    for x,u,v,y,i in rows:yield idx.setdefault(v,len(idx))
def collect():
    root=D.parent/'checkpoint-05'
    a,b,c=load(root/'grid.jsonl'),load(root/'repeat.jsonl'),load(D/'grid.jsonl')
    g=groups(a+b+c)
    B={key(r):r for r in b};C={key(r):r for r in c}
    rng=random.Random(707)
    jobs=[];dev=[]
    for r,f in zip(a,g):
        t=B.get(key(r));u=C.get(key(r))
        if not t:continue
        one=cases(r,set());rng.shuffle(one)
        check=cases(t,set(r['pool']))
        label=(str(f),r['pkg'],r['name'],r['id'],r['site'])
        if len(one)>=256 and len(check)>=8:
            dev.append((label,encode(one[:256]),encode(check)))
        if not u:continue
        pool=one+cases(t,set(),64);rng.shuffle(pool)
        used=set(r['pool']+t['pool'])
        queries=cases(u,used)
        if len(pool)<256 or len(queries)<8:continue
        assert not {j[2] for j in pool}&{j[2] for j in queries}
        # Preserve a second set of 64 examples concentrated on few vs many values.
        buckets=defaultdict(list)
        for z in pool:buckets[z[2]].append(z)
        few=sorted(pool,key=lambda z:list(buckets).index(z[2]))[:64]
        many=[vals[i] for i in range(64) for vals in buckets.values() if len(vals)>i][:64]
        jobs.append((label,encode(pool[:256]+few+many),encode(queries)))
    print('sites first, second, final',len(a),len(b),len(c),'eligible',len(jobs),'dev',len(dev),'families',len({j[0][0] for j in jobs}))
    print('test unsupported after filters',sum(y is None for r in a if key(r) in B and key(r) in C for c in C[key(r)]['calls'] for v,y in zip(C[key(r)]['pool'],c['ys']) if v!=c['ctx'][1] and v not in r['pool']+B[key(r)]['pool']))
    print('observations',sum(len(q[2]) for _,s,q in jobs),'variable sites',sum(int(np.ptp(q[2])>0) for _,s,q in jobs))
    return jobs,dev
if __name__=='__main__':
    tick=time.perf_counter();jobs=collect()
    with (D/'cache.pkl').open('wb') as f:pickle.dump(jobs,f,protocol=5)
    print('seconds',time.perf_counter()-tick)

