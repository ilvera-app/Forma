"""Oracle boundary. No model or action selection here."""
import os,psutil
psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
for k in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):os.environ[k]='1'
from pathlib import Path
import numpy as np
import operator as op,json,hashlib,collections,random
D=Path(__file__).resolve().parent
def sha(x):return hashlib.sha256(x).hexdigest()
def rows(name):return map(json.loads,(D/name).read_text(encoding='utf8').splitlines())
def grids(d):
    # Rejection sampling for no repeated assignments, including across splits.
    rng=random.Random(80100+d);points={}
    while len(points)<1792:
        t=tuple(rng.choice([-1,0,0,1,2]) if rng.random()<.30 else rng.randint(-48,48) for _ in range(d))
        points[t]=None
    z=np.array(list(points))
    return z[:1024],z[1024:1152],z[1152:1280],z[1280:]
ops=dict(Add=op.add,Sub=op.sub,Mult=op.mul,BitAnd=op.and_,BitOr=op.or_,BitXor=op.xor,Mod=op.mod,Div=op.truediv,FloorDiv=op.floordiv,
         Lt=op.lt,LtE=op.le,Gt=op.gt,GtE=op.ge,Eq=op.eq,NotEq=op.ne,USub=op.neg,UAdd=op.pos)
def valid(e,inside=False):
    if not isinstance(e,list):return True
    k,*args=e
    if k in ['Div','FloorDiv','Mod']:
        if inside or not isinstance(args[1],int) or not args[1]:return False
        inside=True
    if k.startswith('Bit') and 'Div' in str(args):return False
    return all(valid(a,inside) for a in args)
def calc(e,X):
    if isinstance(e,int):return e
    if isinstance(e,str):return X[:,int(e[1:])]
    k,*args=e
    v=[calc(a,X) for a in args]
    if k=='Not':return np.logical_not(np.asarray(v[0],bool)).astype(object)
    if k in ['And','Or']:
        y=v[-1]
        for x in v[-2::-1]:
            y=np.where(np.asarray(x,bool),y,x) if k=='And' else np.where(np.asarray(x,bool),x,y)
        return y
    return ops[k](*v)
def oracle(e,X):
    return np.broadcast_to(np.asarray(calc(e,X.astype(object)),bool),(len(X),)).astype(np.uint8)
def prior():
    names=set()
    for f in ['checkpoint-03/strings.json','checkpoint-03/numbers.json']:
        data=json.loads((D.parent/f).read_text())
        names.update(r['pkg'] for r in data['rows'])
    for f in ['checkpoint-02/observations.jsonl','checkpoint-04/observations.jsonl','checkpoint-05/grid.jsonl','checkpoint-05/repeat.jsonl','checkpoint-07/grid.jsonl']:
        names.update(r['pkg'] for r in rows(D.parent/f))
    return {s.lower().lstrip('@') for n in names for s in n.split('/')}
def main():
    old=prior();seen=set();count=collections.Counter();records=[]
    screens={d:grids(d)[0] for d in range(2,7)}
    probes={};owners=set();reserved=set()
    for i,(repo,url,line,d,e) in enumerate(rows('templates.jsonl')):
        owner=repo.split('/')[0].lower()
        if int(sha(owner.encode()),16)%5==0:
            reserved.add(owner);count['reserve']+=1;continue
        if set(repo.lower().split('/'))&old:count['name overlap']+=1;continue
        if d<2 or not valid(e):count['unsupported scope']+=1;continue
        v=oracle(e,screens[d]);p=v.mean()
        if min(p,1-p)<.05:count['screen']+=1;continue
        signature=(d,min(np.packbits(v).tobytes(),np.packbits(1-v).tobytes()))
        if signature in seen:count['screen duplicate']+=1;continue
        seen.add(signature);owners.add(owner)
        records.append([i,d,owner,bool(.25<=p<=.75)])
        probes[str(i)]=[np.packbits(oracle(e,x)).tobytes().hex() for x in grids(d)[1:3]]
    assert owners.isdisjoint(reserved)
    print('excluded',count,'reserve owners',len(reserved),'old name tokens',len(old))
    print('qualified',len(records),'owners',len(owners),'hard',sum(t[3] for t in records),'outcomes',len(records)*512)
    print('slots',collections.Counter(d for i,d,g,h in records))
    (D/'manifest.json').write_text(json.dumps(records))
    (D/'probes.json').write_text(json.dumps(probes))
if __name__=='__main__':main()
