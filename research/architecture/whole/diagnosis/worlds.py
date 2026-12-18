"""Expose anonymous test-by-intervention observations. Explicit guard on reserved history."""
from catalog import *
import numpy as np
from collections import Counter

def manifest(group):
    assert group in DEV+TEST
    record=load(HERE/('observations-'+group+'.json'))
    assert record['upstream']==sha(HERE/('source-'+group+'.json')) and record['method']==sha(HERE/'isolate.py')
    return record['data']
def at(group,version):
    item=manifest(group)[version]
    p=RAW/'public'/(version+'.npy')
    assert item['observations']==sha(p)
    x=np.unpackbits(np.load(p,allow_pickle=False),axis=1,count=item['columns'])
    assert x.shape==(item['rows'],item['columns'])
    return x
def grade(group,version):
    if group not in DEV:
        from sealed_effects import require_forecasts
        require_forecasts()
    item=manifest(group)[version]
    p=RAW/'reserved'/(version+'.npy')
    assert item['reference']==sha(p)
    y=np.load(p,allow_pickle=False)
    assert y.dtype==np.uint8 and y.shape==(item['rows'],)
    return y
def keys(groups):
    return [(g,v)for g in groups for v in manifest(g)]

def census():
    for g in DEV:
        issues=[]
        seen=Counter()
        for v in manifest(g):
            x=at(g,v);y=grade(g,v)
            m=x.sum(1)
            freq=sum(~m.astype(bool))
            unique=len(set(map(bytes,np.packbits(x,axis=1))))
            patterns=np.packbits(x.T,axis=1)
            uniq=set(map(bytes,patterns))
            inside=np.packbits(y).tobytes() in uniq
            bad=int(y.sum())
            exposed=int(y[m!=0].sum())
            issues.append([*map(int,x.shape),int(freq),unique,len(uniq),bad,exposed])
            seen.update(versions=1,available=int(bad>0),many=int(bad>1),matched=int(inside),zero=int(exposed==0),
                        triggered=bad,unseen=bad-exposed,pass_rows=int((m==0).sum()),rows=len(y),artificial=x.shape[1])
            if len(issues)<4:print(v,issues[-1],inside)
        print(g,seen,np.percentile(issues,[0,50,95,100],axis=0).tolist(),flush=True)
if __name__=='__main__':census()
