"""Engineering checks on proposed evidence semantics and numeric updates, not a trained model."""
import os
for key in ['OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS']:
    os.environ[key]='1'
from dataclasses import dataclass, replace
from itertools import permutations
import time, statistics
import numpy as np

@dataclass(frozen=True)
class Record:
    rev:int
    value:str
    source:str
    deps:tuple=()
    valid:bool=True
@dataclass(frozen=True)
class Edit:
    key:str
    expected:int
    value:str
    source:str
    reads:tuple=()
class Conflict(Exception):pass

def batch(state,edits,world='observed'):
    # No read of a sibling's proposed value in the same round.
    targets={e.key for e in edits}
    if len(targets)!=len(edits):raise Conflict('write/write')
    def live(k,version):
        return k in state and state[k].valid and state[k].rev==version
    for e in edits:
        if e.source not in ('observed','derived','imagined'):raise Conflict('origin')
        if world=='observed' and e.source=='imagined':raise Conflict('wrong branch')
        if world=='imagined' and e.source=='observed':raise Conflict('origin')
        if e.source=='derived' and not e.reads:raise Conflict('missing support')
        if e.expected!=(state[e.key].rev if e.key in state else 0):raise Conflict('stale write')
        if any(k in targets or not live(k,v) for k,v in e.reads):raise Conflict('read/write or stale')
        if world=='observed' and any(state[k].source=='imagined' for k,v in e.reads):
            raise Conflict('imagined premise')
    out=state.copy()
    for e in edits:
        origin='imagined' if world=='imagined' else e.source
        out[e.key]=Record(e.expected+1,e.value,origin,e.reads)
    # Simple reference implementation. A reverse index can replace full scans.
    while True:
        bad=[k for k,r in out.items() if r.valid and any(not out[d].valid or out[d].rev!=v for d,v in r.deps)]
        if not bad:return out
        for k in bad:out[k]=replace(out[k],valid=False)
def rejected(s,edits,branch='observed'):
    try:batch(s,edits,branch)
    except Conflict:return True
    return False

def checks():
    a=Edit('input',0,'v1','observed')
    b=Edit('unrelated',0,'v1','observed')
    s=batch({},[a,b])
    s=batch(s,[Edit('prediction',0,'matches','derived',(('input',1),))])
    s=batch(s,[Edit('decision',0,'reuse','derived',(('prediction',1),))])
    future=Edit('later',0,'keep','derived',(('decision',1),))
    change=Edit('input',1,'v2','observed')
    dream=replace(change,source='imagined')
    h=batch(s,[dream],'imagined')
    assert s['decision'].valid and not h['decision'].valid and s['input'].value=='v1'
    assert rejected(s,[dream]) and rejected(h,[Edit('copy',0,'x','derived',(('input',2),))])
    assert rejected(s,[change,change])
    assert rejected(s,[change,Edit('use',0,'x','derived',(('input',1),))])
    r=batch(s,[change])
    assert rejected(r,[future]) and rejected(r,[change])
    assert {k for k in r if not r[k].valid}=={'decision','prediction'}
    assert r['unrelated'] is s['unrelated']
    edits=[change,future,Edit('other',0,'v','observed')]
    # A reader of an indirectly invalidated fact becomes invalid before publication.
    states=[batch(s,list(order)) for order in permutations(edits)]
    assert all(t==states[0] and not t['later'].valid for t in states)
    print('PASS 6 orderings, sibling conflict, stale reads and writes, transitive invalidation, unrelated item, branch isolation')
    # Identical local equation to learn.py, with fixed random weights to isolate the scheduler.
    rng=np.random.default_rng(42)
    x=rng.normal(size=(64,16)).astype(np.float32)
    edges=rng.integers(0,64,size=(64,8))
    W=(rng.normal(size=(32,16))*.18).astype(np.float32)
    def step(state,ix,old):
        h=state.copy()
        for k in ix:
            inp=state if old else h
            msg=inp[edges[k]].sum(0)/15
            h[k]=.5*inp[k]+.5*np.tanh(np.r_[inp[k],msg]@W)
        return h
    order=np.arange(64)
    A=step(x,order,True); B=step(x,order[::-1],True)
    C=step(x,order,False); D=step(x,order[::-1],False)
    assert np.array_equal(A,B) and not np.allclose(C,D)
    print('snapshot vs reversed max gap',np.max(abs(A-B)),'in-place vs reversed',np.max(abs(C-D)))
    # Packed example, separate from the Python implementation above.
    dt=np.dtype([('identity','<u8'),('evidence','<u8'),('scope','<u4'),('version','<u4'),
                 ('branch','<u4'),('offset','<u4'),('degree','<u2'),('origin','u1'),
                 ('status','u1'),('encoder_version','<u4'),('state','<f4',(16,))])
    print('record bytes',dt.itemsize,'with eight 32-bit links and eight revision tags',dt.itemsize+8*8)
    n=1_000_000
    x=rng.standard_normal(size=(n,16),dtype=np.float32)
    refs=rng.integers(0,n,size=(n,8),dtype=np.int32)
    out=np.empty_like(x)
    def run():
        for j in range(0,n,8192):
            sl=slice(j,j+8192)
            m=x[refs[sl]].sum(1)/15
            out[sl]=.5*x[sl]+.5*np.tanh(np.concatenate((x[sl],m),axis=1)@W)
    run()
    times=[]
    for _ in range(3):
        t=time.perf_counter();run();times.append(time.perf_counter()-t)
    assert np.isfinite(out).all()
    for k in (0,8191,8192,n-1):
        expected=.5*x[k]+.5*np.tanh(np.r_[x[k],x[refs[k]].sum(0)/15]@W)
        np.testing.assert_allclose(out[k],expected,atol=1e-6)
    print('million synthetic nodes, dense numeric arrays + adjacency bytes',x.nbytes+refs.nbytes+out.nbytes,'seconds',times,'median',statistics.median(times))
if __name__=='__main__':checks()
