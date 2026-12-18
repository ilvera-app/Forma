"""Custodian of the historical fault bit. Export anonymized artificial matrices unchanged."""
from catalog import *
import numpy as np
from collections import Counter
import os

def read_csv(item):
    path=RAW/item['name']
    assert sha(path)==item['sha']
    with path.open('rb') as f:
        header=f.readline().rstrip(b'\r\n').split(b',')
        types=f.readline().rstrip(b'\r\n').split(b',')
        assert header[:3]==[b'testType',b'test',b'bug']and types[:3]==[b'-',b'-',b'-']
        width=len(header)-3
        assert width>0 and len(types)==len(header) and len(set(header[3:]))==width
        tests=[]
        origin=[]
        vectors=[]
        for i,line in enumerate(f):
            view=line.rstrip(b'\r\n')
            if not view:raise ValueError((path.name,'empty',i))
            lead=view[:-(2*width+2)+1]
            assert lead[-1:]==b',',(path.name,i,lead[-10:])
            category,name=lead[:-1].split(b',',1)
            assert name and category
            observation=view[-(2*width+1):]
            assert len(observation)==width*2+1 and observation[1::2]==b','*width,(path.name,i,'format')
            tests.append(name);origin.append(category)
            vectors.append(observation[::2])
    bits=np.frombuffer(b''.join(vectors),dtype='u1').reshape(len(tests),width+1)-ord('0')
    assert len(tests)>0 and bits.max()<=1
    return bits,tests,origin,types[3:]

def reorder(name,dim,n):
    k=int(hashbytes(('/forma/decisions/2026/'+name+'/'+dim).encode())[:16],16)
    return np.random.default_rng(k).permutation(n)
def persist(f,x):
    if f.exists():assert np.array_equal(np.load(f,allow_pickle=False),x)
    else:
        tmp=f.with_suffix('.partial')
        with tmp.open('wb')as out:np.save(out,x,allow_pickle=False)
        tmp.replace(f)
    return sha(f)

def create(group):
    index=HERE/('source-'+group+'.json')
    meta=load(index)
    assert meta['inventory']==sha(HERE/'inventory.json')
    reports={}
    names=set()
    out=RAW/'public';out.mkdir(exist_ok=True)
    ref=RAW/'reserved';ref.mkdir(exist_ok=True)
    start=time.perf_counter()
    for j,item in enumerate(meta['files']):
        name=item['name'].split('.big')[0]
        assert name not in names
        names.add(name)
        bits,tests,origin,ops=read_csv(item)
        n,w=bits.shape
        rows=reorder(name,'row',n)
        cols=reorder(name,'column',w-1)
        x=bits[rows[:,None],1+cols[None]]
        y=bits[rows,0]
        assert x.shape==(n,w-1)
        assert np.array_equal(x[np.argsort(rows)][:,np.argsort(cols)],bits[:,1:])
        assert np.array_equal(y[np.argsort(rows)],bits[:,0])
        public=persist(out/(name+'.npy'),np.packbits(x,axis=1))
        hidden=persist(ref/(name+'.npy'),y)
        reports[name]=dict(observations=public,reference=hidden,rows=n,columns=w-1,
                  repeated_names=n-len(set(tests)),kinds=dict(Counter(v.decode('ascii')for v in origin)),
                  operators=dict(Counter(v.decode('ascii')for v in ops)))
        if j%35==0:print(group,j,round(time.perf_counter()-start,2),flush=True)
    f=HERE/('observations-'+group+'.json')
    put(f,dict(upstream=sha(index),method=sha(HERE/'isolate.py'),data=reports))
    print(group,len(reports),sum(v['rows']for v in reports.values()),sum(v['columns']for v in reports.values()),flush=True)
if __name__=='__main__':
    assert __debug__
    for v in dict(dev=DEV,test=TEST)[sys.argv[1]]:create(v)
