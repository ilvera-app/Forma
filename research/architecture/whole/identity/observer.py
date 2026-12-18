"""Calibration of a bidirectional observer. No held output, semantic names or role labels."""
from pathlib import Path
from dataclasses import asdict
import time,sys,random
from design import D,N,RAW,read,sha,save
from relation import fit,Local

SOURCES=('git','package')
GROUPS=('one','both')
LOCK=('protocol.md','algebra.md','design.py','relation.py','boundaries.py','interfaces.py','observer.py','audit.py','measurement.md')

def check():
    lock=read(D/'lock.json')
    assert all(sha(D/f)==lock['modules'][f]for f in LOCK)
    assert lock['design']==sha(D/'design.json')
    assert lock['boundaries']==sha(D/'boundaries.json')
    return read(D/'design.json')

def freeze():
    from interfaces import git_info,pkg_info
    assert sha(D/'design.json')==read(D/'boundaries.json')['design']
    save(D/'lock.json',dict(environment={'git':git_info(),'package':pkg_info()},modules={f:sha(D/f)for f in LOCK},
                            design=sha(D/'design.json'),boundaries=sha(D/'boundaries.json')))
    check()

def learn(values,settings,fault):
    replies=[values[str(x)][:]for x in settings]
    if fault:
        for i in range(len(replies[0])):
            a,b=random.Random(921271+i).sample(range(len(replies)),2)
            replies[a][i]=None
            replies[b][i]^=1
    return fit(N,settings,replies,int(fault))
def dump(model):return [None if f is None else asdict(f) for f in model]
def restore(obj):return tuple(None if f is None else Local(tuple(f['args']),f['truth'])for f in obj)

def calibrate():
    design=check()['query']['separated']
    state={}
    inputs={}
    start=time.perf_counter()
    for source in SOURCES:
        path=RAW/(source+'-study.json')
        data=read(path)
        inputs[source]=sha(path)
        for group in GROUPS:
            assert set(map(int,data[group]))=={0,*design}
            assert not any(data[group]['0'])
            state[source+'-'+group]={key:dump(learn(data[group],design,f)) for key,f in [('clean',False),('fault',True)]}
    save(D/'models.json',dict(inputs=inputs,lock=sha(D/'lock.json'),models=state))
    save(D/'milestone.json',dict(seconds=round(time.perf_counter()-start,6),fit=sha(D/'models.json')))
    verify()
    print('fit locked',sha(D/'models.json'),flush=True)
def verify():
    spec=check()
    rec=read(D/'models.json')
    assert rec['lock']==sha(D/'lock.json')
    for s,k in rec['inputs'].items():assert sha(RAW/(s+'-study.json'))==k
    assert read(D/'milestone.json')['fit']==sha(D/'models.json')
    return spec,rec['models']

if __name__=='__main__':
    assert __debug__
    {'freeze':freeze,'calibrate':calibrate,'check':verify}[sys.argv[1]]()
