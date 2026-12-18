"""Changing evidence, versioned in-memory branches, independent updates and race schedules."""
from fileset import *
from compile_all import load_checked
from rope import *
from dataclasses import replace
from threading import Barrier
from machine import difference
from proof import compare
import os

def reject(action):
    try:action()
    except (ValueError,TypeError):return 1
    raise AssertionError('missing refusal')

def stress(name,kernel):
    counts=Counter()
    root_space=Regions(kernel,name.encode())
    alt=Regions(kernel,name.encode()+b" later")
    base=pieces(name,SIZES[0])
    table=root_space.create(base)
    assert root_space.audit(table)
    m=kernel.model
    ask=membership(name)
    rng=random.Random(9386)
    frozen=[]
    edits=[]
    source=materialize(table);root=table
    max_height=0
    for i in range(1200):
        if i%80==0:source=materialize(table);root=table
        if i%80==79:
            start=0;n=len(source);x=b''
        elif i%23==0:
            start=rng.randint(0,len(source));n=0;x=rng.randbytes(CHUNK*3+13)
        elif i%4==0:
            start=rng.randint(0,len(source));n=min(len(source)-start,rng.randint(0,20397));x=rng.randbytes(rng.randint(0,2000))
        else:
            start=rng.randint(0,len(source));n=min(49,len(source)-start)
            old=source[start:start+n]
            x=rng.choice([b'',old,rng.randbytes(rng.randint(1,21)),base[0][:rng.randint(1,100)]])
        if i%53==0:frozen.append((root,source))
        before=root
        root=root_space.splice(root,start,n,x)
        source=source[:start]+x+source[start+n:]
        assert materialize(root)==source and root.size==len(source)
        assert abs(len(source)-before.size)==abs(len(x)-n)
        assert root.action==kernel.transform(source)
        assert root_space.answer(root)==original(name,source)
        assert root_space.suffix(root)==m.complete(source)
        counts['splices']+=1
        counts['invalid']+=int(not root_space.answer(root))
        max_height=max(max_height,root.height)
        if i%11==0:
            assert root_space.audit(root)
            assert root_space.answer(root)==ask(source)
            counts['audited']+=1
    for snapshot,old in frozen:
        assert materialize(snapshot)==old and root_space.answer(snapshot)==ask(old)
        counts['retained']+=1
    counts['max_height']=max_height
    # Compare arbitrary multi-block proposals and thread completion order.
    big=pieces(name,SIZES[1]);start=root_space.create(big)
    for i in range(64):
        indices=rng.sample(range(len(big)),rng.randint(2,31))
        bundle=[(j,rng.randbytes(rng.randint(0,8122)))for j in indices]
        serial=root_space.parallel(start,bundle)
        concurrent=root_space.parallel(start,reversed(bundle),2)
        original_view=list(big)
        sequential=start
        for j,s in bundle:
            original_view[j]=s
            sequential=root_space.change(sequential,j,s)
        assert serial.mark==concurrent.mark==sequential.mark
        assert materialize(concurrent)==b''.join(original_view)
        assert serial.action==kernel.transform(b''.join(original_view))
        counts['parallel_batches']+=1
        counts['blocks']+=len(bundle)
    assert start.mark==root_space.create(big,2).mark
    stable=root_space.create(base)
    for bad in [replace(stable,mark=b'wrong'),replace(stable,action=bytes([254])*len(stable.action)),
                replace(stable,count=stable.count+1),replace(stable,size=stable.size-1),replace(stable,code=b'elsewhere'),
                replace(stable,right=stable.left),replace(stable,left=replace(stable.left,height=0))]:
        counts['tampered']+=reject(lambda:root_space.audit(bad))
    for fn in (lambda:alt.answer(stable),lambda:alt.suffix(stable),lambda:alt.change(stable,0,b''),
               lambda:alt.branch(None,stable),lambda:root_space.splice(stable,-1,1,b''),
               lambda:root_space.parallel(stable,[(1,b''),(1,b'a')]),
               lambda:root_space.splice(stable,0,stable.size+1,b''),lambda:kernel.advance(b'',-1)):
        counts['bad_calls']+=reject(fn)
    live=Sandbox(root_space,stable,b'validate')
    prior=live.snapshot()
    candidate=live.prepare(prior,[(0,base[0])])
    forged=replace(candidate,root=replace(stable,size=1))
    assert not live.apply_in_copy(forged)and live.cancel(candidate)and not live.apply_in_copy(candidate)
    counts['forged']+=1;counts['canceled']+=1
    ahead=live.prepare(prior,[(0,base[0])])
    live.change_task(b'complete');live.change_task(b'validate')
    assert not live.apply_in_copy(ahead)and live.prepare(prior,[])is None
    counts['stale_task']+=1
    temporary=live.prepare(live.snapshot(),[(1,base[1])])
    live.reload(alt)
    assert not live.apply_in_copy(temporary)
    live.reload(root_space)
    assert live.snapshot().root.mark==stable.mark and live.snapshot().stamp!=prior.stamp
    counts['stale_reload']+=1
    invalid=next(w for w,x in zip(m.minimal_words,m.completions)if x is None)
    disallowed=live.prepare(live.snapshot(),[(0,invalid+base[0])])
    assert not live.apply_in_copy(disallowed)
    counts['invalid_rejected']+=1
    with ThreadPoolExecutor(max_workers=2)as pool:
        for i in range(90):
            point=live.snapshot()
            slots=[live.prepare(point,[(i%len(base),base[i%len(base)])])for k in range(2)]
            barrier=Barrier(2)
            def use(token):
                barrier.wait(timeout=20)
                return live.apply_in_copy(token)
            result=list(pool.map(use,slots))
            assert sum(result)==1
            assert not any(live.apply_in_copy(x)for x in slots)
            after=live.snapshot()
            assert after.order==point.order+1 and after.stamp!=point.stamp and after.root.mark==point.root.mark
            counts['races']+=1
    # Transition corruption must fail equivalence even with an otherwise intact binary.
    assert len(m)>1
    acceptance=list(m.accepting);acceptance[0]=not acceptance[0]
    invalid_final=replace(m,accepting=tuple(acceptance))
    assert compare(m,invalid_final)is None and difference(m,invalid_final)==b''
    counts['final_rejected']+=1
    for j in range(len(m)):
        a=tuple(((q+1)%len(m))if k==0 else q for k,q in enumerate(m.transition[j]))
        corrupted=replace(m,transition=m.transition[:j]+(a,)+m.transition[j+1:])
        assert difference(m,corrupted)is not None and compare(m,corrupted)is None
        counts['changed_rule']+=1
    return counts

def main():
    all_data={}
    for name in NAMES:
        tested=stress(name,load_checked(name))
        print(name,dict(tested),flush=True)
        all_data[name]=tested
    put(D/'rope-checks.json',dict(tests=all_data,methods={f:sha(D/f)for f in
                       ('rope.py','rope_checks.py','backend.py','samples.json','compiled.json','editing.md')}))
if __name__=='__main__':
    assert __debug__
    main()
