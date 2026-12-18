"""Post-forecast analysis of recorded transitions. No observations from this module may enter blind learning."""
from interfaces import *
from machine import Machine,difference
from collections import Counter,deque
from native import verify,record,files,permission
import numpy as np
import psutil

def stored(name):return RAW/(name+'-proof.json')
def load_raw(name):
    permission(name)
    identity=verify(name)
    if identity['status']!='closed':return identity,None,None
    graph,end,_=files(name)
    n=identity['state_entries']
    matrix=np.memmap(graph,dtype='<u4',mode='r',shape=(n,256))
    final=np.fromfile(end,dtype='B')
    require(final.shape==(n,)and final.max()<=1 and matrix.max()<n,'bad native state IDs')
    return identity,matrix,final

def classify(matrix,final):
    """Refine the partition by all successor classes. No teacher credentials."""
    n=len(final)
    labels=final.astype(np.uint32)
    sizes=[]
    for _ in range(512):
        classes={}
        representatives=[]
        successor=np.zeros(n,dtype='u4')
        for s in range(0,n,2048):
            group=labels[matrix[s:s+2048]]
            for i,arr in enumerate(group,s):
                k=final[i],arr.tobytes()
                if k not in classes:
                    representatives.append(i)
                    classes[k]=len(classes)
                successor[i]=classes[k]
        sizes.append(len(classes))
        if np.array_equal(labels,successor):
            representative_rows=labels[matrix[representatives]]
            m=Machine(tuple(map(bool,final[representatives])),tuple(map(tuple,representative_rows.tolist())))
            return m,labels,sizes
        if len(classes)>8192:raise OverflowError('unusually large quotient')
        labels=successor
    raise OverflowError('no stable partition')

def check_quotient(matrix,final,q,labels):
    require(len(labels)==len(final) and labels[0]==0 and 0<=labels.min()<=labels.max()<len(q),'bad map')
    require(all(v is not None for v in q.minimal_words),'unreachable output state')
    goal=np.array(q.accepting,dtype='B')
    steps=np.array(q.transition,dtype='u4')
    require(np.array_equal(goal[labels],final),'wrong terminal')
    for s in range(0,len(final),2048):
        before=labels[s:s+2048]
        want=labels[matrix[s:s+2048]]
        have=steps[before]
        require(np.array_equal(want,have),'inconsistent transition')

def quotient(name):
    identity,matrix,final=load_raw(name)
    if matrix is None:return None
    target=stored(name)
    pin=dict(native=sha(record(name)),implementation=sha(D/'proof.py'),model=sha(D/'machine.py'))
    path=RAW/(name+'-classes.u32')
    if target.exists():
        r=load(target)
        require(r['pins']==pin and r['map']==sha(path),'changed quotient')
        q=Machine.parse(r['model']);labels=np.fromfile(path,dtype='<u4')
        check_quotient(matrix,final,q,labels)
        return q
    start=time.perf_counter();cpu=time.process_time()
    q,labels,steps=classify(matrix,final)
    check_quotient(matrix,final,q,labels)
    # Validate that the observed access strings map to their recorded quotient states.
    with files(name)[2].open('rb') as f:
        for i,k in enumerate(labels):
            size=f.read(2)
            require(len(size)==2,'missing access')
            n=int.from_bytes(size,'little');w=f.read(n)
            require(len(w)==n and q.advance(w)==k,'unrecognized access')
        require(not f.read(),'extra words')
    if not path.exists():labels.astype('<u4').tofile(path)
    require(np.array_equal(np.fromfile(path,dtype='<u4'),labels),'map bytes changed')
    put(target,dict(pins=pin,map=sha(path),model=q.export(),refinement=steps,raw=len(labels),quotient=len(q),
                    edges=matrix.size,seconds=time.perf_counter()-start,cpu=time.process_time()-cpu,
                    peak_mib=psutil.Process().memory_info().peak_wset/2**20))
    return q

def compare(a,b):
    # Independent order. Close a relation by explicitly exploring its finite obligation set.
    reached={(0,0)}
    stack=[(0,0)]
    while stack:
        i,j=stack.pop()
        if a.accepting[i]!=b.accepting[j]:return None
        for p in set(zip(a.transition[i],b.transition[j])):
            if p not in reached:
                reached.add(p);stack.append(p)
    return reached

def shortest(model):
    """Independent Bellman fixed point and lexicographic witness audit."""
    n=len(model)
    rank=np.where(np.asarray(model.accepting,bool),0,n+1)
    edges=np.asarray(model.transition)
    for _ in range(n):
        later=np.minimum(rank,1+rank[edges].min(1))
        if np.array_equal(rank,later):break
        rank=later
    suffixes=[]
    for i,dist in enumerate(rank):
        if dist>n:suffixes.append(None);continue
        state=i;v=b''
        for _ in range(dist):
            step=int(np.argmin(rank[edges[state]]))
            assert rank[edges[state,step]]==rank[state]-1
            v+=bytes([step]);state=model.transition[state][step]
        assert model.accepting[state]
        suffixes.append(v)
    return tuple(suffixes)

def judge(m,q,ask):
    counter=difference(m,q)
    closure=compare(m,q)
    assert (counter is None)==(closure is not None)
    if counter is not None:
        assert ask(counter)==q.accept(counter)!=m.accept(counter)
    # Even rejected proposals get an independently measured repair score.
    actual=shortest(q)
    support=Counter();examples={}
    for i,x in enumerate(q.minimal_words):
        suffix=m.complete(x)
        ref=actual[i]
        support['tested']+=1
        support['originally_complete']+=int(ref==b'')
        support['impossible']+=int(ref is None)
        support['needs_bytes']+=int(ref is not None and len(ref)>0)
        right=suffix==ref
        support['exact']+=int(right)
        if suffix is not None:
            valid=ask(x+suffix)
            support['invalid_output']+=int(not valid)
            assert valid==q.accept(x+suffix)
        if not right and not examples:
            show=lambda v:None if v is None else v.hex()
            examples.update(prefix=x.hex(),chosen=show(suffix),wanted=show(ref))
    if closure is not None:
        for i,j in closure:
            assert m.completions[i]==actual[j]
        assert support['exact']==len(q)and not support['invalid_output']
    return dict(exact=counter is None,states=len(m),classes=len(m.samples),pairs=0 if closure is None else len(closure),
                counterexample=None if counter is None else counter.hex(),completion=dict(support),example=examples)
if __name__=='__main__':
    assert __debug__
    for name in sys.argv[1:]:
        q=quotient(name)
        print(name,len(q)if q else None,flush=True)
