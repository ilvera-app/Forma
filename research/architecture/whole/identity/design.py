"""Compile a separated experiment design using no program outputs."""
from pathlib import Path
import hashlib,json,itertools,random,time
import numpy as np
from relation import possible,codes

D=Path(__file__).parent
RAW=D/'raw'
N=10
M=4
def sha(f):
    return hashlib.sha256(Path(f).read_bytes()).hexdigest()
def save(f,data):
    f=Path(f)
    f.parent.mkdir(exist_ok=True,parents=True)
    b=(json.dumps(data,sort_keys=True,indent=2)+'\n').encode()
    if f.exists()and f.read_bytes()!=b:raise RuntimeError('record already exists '+str(f))
    f.write_bytes(b)
def read(f):return json.loads(Path(f).read_bytes())

def separation(xs):
    k=codes(N,tuple(xs))
    return min((a^b).bit_count() for a,b in itertools.combinations(k,2))

def greedy(seed):
    xs=random.Random(seed).sample(range(1,1<<N),344)
    replies=np.array([[f(x) for f in possible(N)] for x in xs],np.uint8)
    a,b=np.triu_indices(len(possible(N)),1)
    bits=np.packbits(replies[:,a]^replies[:,b],axis=1,bitorder='little')
    masks={x:int.from_bytes(m.tobytes(),'little')for x,m in zip(xs,bits)}
    coverage=[(1<<len(a))-1]+[0]*(M-1)
    design=[]
    while any(coverage):
        def score(item):
            _,mask=item
            return sum(((mask&group).bit_count()<<(2*(M-1-k))) for k,group in enumerate(coverage))
        x,m=max(masks.items(),key=score)
        masks.pop(x)
        design.append(x)
        coverage=[(group&~m)|(m&coverage[k-1] if k else 0)for k,group in enumerate(coverage)]
    # Discard redundant settings without weakening the guarantee.
    for x in tuple(reversed(design)):
        trimmed=[v for v in design if x!=v]
        if separation(trimmed)>=M:design=trimmed
    return design

def main():
    start=time.perf_counter()
    attempts=[greedy(725+v)for v in range(12)]
    win=min(attempts,key=lambda xs:(len(xs),tuple(xs)))
    assert separation(win)>=M and len(win)<=48
    randoms=[random.Random(27468+i).sample(range(1,1<<N),len(win)) for i in range(20)]
    trials=dict(separated=win,single=[1<<i for i in range(N)])
    trials.update({f'random-{i:02}':v for i,v in enumerate(randoms)})
    spec=dict(query=trials,distance={s:separation(x) for s,x in trials.items()},candidate_lengths=list(map(len,attempts)),
              n=N,bound=M,functions=len(possible(N)),sources={f:sha(D/f) for f in ['relation.py','design.py','protocol.md','algebra.md']})
    save(D/'design.json',spec)
    print('chosen',win,'distance',spec['distance'],'s',time.perf_counter()-start)
if __name__=='__main__':main()
