import os,psutil
psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
for k in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):os.environ[k]='1'
from pathlib import Path
import numpy as np
import operator,itertools,json,collections,hashlib,time,sys,random
D=Path(__file__).resolve().parent
P=D.parents[1]/'checkpoint-08'
def sha(s):return hashlib.sha256(s).hexdigest()
def save(name,v):(D/name).write_text(json.dumps(v,indent=2))
def load(name):return json.loads((D/name).read_text(encoding='utf-8-sig'))
def old():return map(json.loads,(P/'templates.jsonl').read_text().splitlines())
def walk(e):
    if isinstance(e,list):
        yield e
        for a in e[1:]:yield from walk(a)
def key(e):return json.dumps(e,separators=(',',':'))
def normalize(e):
    seen={}
    def rec(t):
        if isinstance(t,list):return [t[0],*[rec(x) for x in t[1:]]]
        if isinstance(t,int):return t
        return 'v'+str(seen.setdefault(t,len(seen)))
    p=rec(e)
    return p,len(seen)
def grids(d):
    rng=random.Random(10000+d)
    points={}
    while len(points)<840:
        k=len(points)
        bound=64 if d>1 and k<328 else 12000
        x=tuple(rng.randint(-bound,bound) if rng.random()<.57 else rng.randint(-10,10) for _ in range(d))
        # Never pass zero as a raw divisor. Internal zero results still possible.
        if all(x):points[x]=None
    z=np.array(list(points),dtype=np.int64)
    return z[:256],z[256:288],z[288:320],z[328:]

