"""Identical, versioned updates with arbitrary measurement order. No inter-arm caches."""
from revision_inputs import *
from revision import Revision,Conflict
from compile_all import load_checked
from speed import percentiles
from collections import defaultdict,Counter
from dataclasses import replace
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
import psutil

TYPES=('boundary','rope','full_path','stop')
SEEDS=(646104,793526,282073)
def pins():
    return dict(code={f:sha(D/f)for f in ('cache.md','compiled.json','editing.md','revision-inputs.json','revision_inputs.py',
                'rope.py','revision.py','revision_study.py','revision-lock.json','revision_run.py','backend.py','speed.py')},environment=versions(),seeds=list(SEEDS))
def must_hold(f):
    try:f()
    except Conflict:return
    raise AssertionError('an invalid record was used')

def challenge(name,kernel):
    blocks=source(name,SIZES[0])
    schedule=list(stream(name,blocks,kernel.model,SEEDS[0]))
    counts=Counter()
    for method in TYPES:
        scope=name.encode()
        v=Revision(kernel,blocks,scope,method)
        for _,k,x,y in schedule:
            before=v.last
            d,_,_=v.change(before,k,x)
            assert d.success==y and v.audit(d)
            must_hold(lambda:v.change(before,k,x))
            counts['stale']+=1
        finish=v.last
        assert v.audit(finish)
        saved=list(v.history)
        def recover(entries=saved,identity=finish,tag=scope,inputs=blocks):
            return Revision.reopen(kernel,inputs,tag,entries,identity,method)
        clean=recover();assert clean.last==finish and clean.audit(clean.last)
        must_hold(lambda:clean.change(finish,0,blocks[0]))
        counts['restart']+=1
        # Identical bytes under a new generation cannot revive an earlier decision.
        t=clean.last
        updated,_,_=clean.change(t,0,clean.contents(t)[0])
        assert t.state==updated.state and t.tag!=updated.tag
        must_hold(lambda:clean.change(t,0,blocks[0]))
        counts['same_value_new_revision']+=1
        for position in (0,len(saved)//2,len(saved)-1):
            item=saved[position]
            for bad in (replace(item,position=(item.position+1)%len(blocks)),replace(item,chunk=item.chunk+b'x'),
                        replace(item,decision=replace(item.decision,success=not item.decision.success))):
                altered=list(saved);altered[position]=bad
                must_hold(lambda:recover(altered))
                counts['tampered']+=1
        must_hold(lambda:recover(saved[:-1]))
        must_hold(lambda:recover(tag=scope+b'/other'))
        must_hold(lambda:recover(inputs=(*blocks[:-1],b'')))
        must_hold(lambda:recover(identity=replace(finish,tag=b'wrong')))
        counts['tampered']+=4
        if method in ('stop','full_path'):v.index.table[-1]=bytes([255])*len(kernel.model)
        elif method=='boundary':v.index.cache.states[1]=-1
        else:v.index.root=replace(v.index.root,mark=b'wrong')
        try:v.audit(finish)
        except (Conflict,ValueError):pass
        else:raise AssertionError
        must_hold(lambda:v.change(finish,0,blocks[0]))
        assert not v.active;counts['revoked']+=1
        with ThreadPoolExecutor(max_workers=2)as pool:
            for j in range(50):
                barrier=Barrier(2)
                mark=clean.last
                def attempt(i):
                    barrier.wait(timeout=10)
                    try:clean.change(mark,i,blocks[i])
                    except Conflict:return 0
                    return 1
                assert sum(pool.map(attempt,(1,2)))==1
                counts['races']+=1
            assert clean.audit(clean.last)
    print(name,counts,flush=True)
    return counts

def study(name,size,seed,kernel):
    in_data=source(name,size)
    events=list(stream(name,in_data,kernel.model,seed))
    scope=(name+' '+str(size)+' '+str(seed)).encode()
    assert len(events)==384
    setup={};all_data={}
    order=list(TYPES);rng=random.Random(seed*91841);rng.shuffle(order)
    for k in order:
        t=time.perf_counter_ns()
        session=Revision(kernel,in_data,scope,k)
        elapsed=time.perf_counter_ns()-t
        setup[k]=elapsed/1e6
        all_data[k]=session
    current=list(in_data)
    states=[]
    extra={}
    tags=Counter()
    logical=Counter()
    for i,(category,j,x,truth)in enumerate(events):
        current[j]=x
        rng.shuffle(order)
        snapshots=[]
        step={}
        for k in order:
            s=all_data[k];prior=s.last
            t=time.perf_counter_ns()
            item,work,levels=s.change(prior,j,x)
            dt=time.perf_counter_ns()-t
            step[k]=dt
            snapshots.append(item)
            logical[k+'_bytes']+=work
            logical[k+'_joins']+=levels
            if k=='stop':
                logical['unchanged_leaf']+=int(levels==0)
                logical['to_root']+=int(levels==len(in_data).bit_length()-1)
        assert all(item==other for other in snapshots)
        raw=b''.join(current)
        assert item.success==truth==original(name,raw) and item.state==kernel.advance(raw)
        if i%127==1:assert item.success==membership(name)(raw)
        tags[category]+=1;tags['accepted']+=int(item.success)
        states.append(dict(case=category,revision=item.tag.hex(),ns=step))
    assert len(set(r['revision']for r in states))==len(states)
    history=all_data['stop'].history
    for k,s in all_data.items():
        assert s.audit(s.last)and s.history==history
        old=[]
        for i in [0,5,85,135,203,300,383]:
            # Equivalent evidence from another instance must not act as a local snapshot handle.
            mark=s.history[i].decision
            assert mark==history[i].decision
            if k!='stop':must_hold(lambda:s.contents(history[i].decision))
            t=time.perf_counter_ns()
            view=s.contents(mark)
            old.append(time.perf_counter_ns()-t)
            assert kernel.advance(b''.join(view))==mark.state
        t=time.perf_counter_ns()
        recovered=Revision.reopen(kernel,in_data,scope,history,s.last,k)
        reopen=time.perf_counter_ns()-t
        assert recovered.last==s.last and recovered.audit(s.last)
        extra[k]=dict(restore=percentiles(old),replay_ms=reopen/1.e6)
    return dict(events=states,tags=tags,work=logical,setup_ms=setup,recovery=extra,latest=history[-1].decision.tag.hex(),
                  peak_mib=psutil.Process().memory_info().peak_wset/2**20)

def results(payloads):
    group={}
    for cohort,records in payloads.items():
        timings={k:percentiles([item['ns'][k] for trial in records for item in trial['events']]) for k in TYPES}
        per_run=[{k:percentiles([r['ns'][k]for r in trial['events']])for k in TYPES}for trial in records]
        works=sum((Counter(t['work'])for t in records),Counter())
        tags=sum((Counter(t['tags'])for t in records),Counter())
        comparison={key:timings['stop'][key]/timings['boundary'][key]for key in ('p50_us','p95_us')}
        group[cohort]=dict(cases=tags,total=sum(len(v['events'])for v in records),clock=timings,repeats=per_run,
              comparison=comparison,work=works,peak_mib=max(r['peak_mib']for r in records),
              setup_ms=[r['setup_ms']for r in records],recovery=[r['recovery']for r in records])
    all_records=list(itertools.chain.from_iterable(payloads.values()))
    large=[r for k,v in payloads.items()if not k.endswith('-65536')for r in v]
    full={k:percentiles([item['ns'][k]for trial in large for item in trial['events']])for k in TYPES}
    tests=dict(boundary=full['stop']['p95_us']<full['boundary']['p95_us'],rope=full['stop']['p95_us']<full['rope']['p95_us'],
               median=full['stop']['p50_us']<=1.25*full['boundary']['p50_us'])
    return dict(larger=full,comparisons=tests,groups=group,n=sum(len(v['events'])for v in all_records))

def main():
    put(D/'revision2-lock.json',pins())
    trials=defaultdict(list)
    evidence={}
    tests={}
    for name in NAMES:
        kernel=load_checked(name)
        tests[name]=challenge(name,kernel)
        for n in SIZES:
            key=f'{name}-{n}'
            for k in SEEDS:
                dest=RAW/(key+f'-{k}-revisions.json')
                if not dest.exists():
                    d=study(name,n,k,kernel)
                    put(dest,dict(lock=sha(D/'revision2-lock.json'),result=d))
                item=load(dest)
                assert item['lock']==sha(D/'revision2-lock.json')
                trials[key].append(item['result'])
                evidence[dest.name]=sha(dest)
            view=results(trials)['groups'][key]if n!=65536 or len(trials)>1 else None
            if view:print(key,{k:round(p['p95_us'],2)for k,p in view['clock'].items()},flush=True)
    report=results(trials)
    print({k:[v['p50_us'],v['p95_us']]for k,v in report['larger'].items()},report['comparisons'],flush=True)
    put(D/'revisions.json',dict(inputs=evidence,claims=tests,trial=sha(D/'revision2-lock.json'),record=report))

if __name__=='__main__':
    assert __debug__
    main()
