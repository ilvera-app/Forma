"""Identical, deterministic file versions through four update paths and a scan-only baseline."""
from fileset import *
from compile_all import load_checked
from rope import Regions,Boundaries,serialize,materialize
from collections import defaultdict,Counter
from statistics import median
import math,psutil

def percentiles(ns):
    v=sorted(ns)
    return dict(n=len(v),p50_us=median(v)/1000,p95_us=v[math.ceil(.95*len(v))-1]/1000,max_us=max(v)/1000,total_s=sum(v)/1.e9)
def environment():
    return dict(samples=sha(D/'samples.json'),trial=sha(D/'speed.py'),code=sha(D/'rope.py'),
               kernels=sha(D/'compiled.json'),runtime=versions(),contract=sha(D/'editing.md'),
               workloads=list(SIZES),subjects=list(NAMES))

def source_check(name,blocks):
    dec=codecs.getincrementaldecoder(name)('strict')
    try:
        for chunk in blocks:dec.decode(chunk,False)
        dec.decode(b'',True)
        return True
    except UnicodeError:return False

def run(name,size,native):
    original_parts=pieces(name,size)
    assert len(original_parts)==size//CHUNK
    feed=list(schedule(name,original_parts,native.model))
    ask=membership(name)
    seq=random.Random(764589+size)
    rows=[]
    history=[];cost=defaultdict(list);modes=defaultdict(lambda:defaultdict(list))
    counts=Counter()
    setup={}
    task=Regions(native,name.encode())
    # Cold construction, storing the initial trusted reference once.
    begin=time.perf_counter_ns()
    frames=Boundaries(native,original_parts)
    setup['checkpoints_ms']=(time.perf_counter_ns()-begin)/1.e6
    begin=time.perf_counter_ns()
    root=task.create(original_parts)
    setup['persistent_ms']=(time.perf_counter_ns()-begin)/1.e6
    base=root
    active=list(original_parts)
    first=b''.join(active)
    assert original(name,first)and source_check(name,active)and ask(first)
    assert task.answer(root)and root.action[0]==frames.end()==native.advance(first)
    expected=hashlib.sha256(first).hexdigest()
    old=[(root,expected)]
    use=['decode','full','checkpoint','persistent','scan']
    maxdepth=0
    event=hashlib.sha256()
    for i,(category,j,x)in enumerate(feed):
        active[j]=x
        assembled=b''.join(active)
        seq.shuffle(use)
        stamp={}
        scores={}
        previous=root
        measured=None
        for mode in use:
            t=time.perf_counter_ns()
            if mode=='decode':v=original(name,b''.join(active))
            elif mode=='full':v=native.accept(b''.join(active))
            elif mode=='checkpoint':v,measured=frames.update(j,x)
            elif mode=='persistent':root=task.change(root,j,x);v=task.answer(root)
            else:v=native.accept(assembled)
            elapsed=time.perf_counter_ns()-t
            scores[mode]=v
            cost[mode].append(elapsed);stamp[mode]=elapsed
            modes[category][mode].append(elapsed)
        assert measured is not None
        assert len(set(scores.values()))==1
        decision=scores['persistent']
        assert decision==source_check(name,active)
        assert root.size==len(assembled)and root.action[0]==frames.end()
        assert previous is not root and previous.mark!=root.mark
        if category.endswith('restore'):assert root.mark==base.mark and decision
        if i%19==0:
            assert ask(assembled)==decision
            counts['full_per_byte_replays']+=1
        if i%13==0:old.append((root,hashlib.sha256(assembled).hexdigest()))
        if i%24==0:
            assert native.transform(assembled)==root.action
            counts['all_entry_comparisons']+=1
        counts[category]+=1;counts['cases']+=1
        counts['accepted']+=int(decision)
        counts['rejected']+=int(not decision)
        counts['boundary_work']+=measured;counts['summary_input_bytes']+=len(x)
        counts['full_bytes']+=len(assembled)
        counts['suffix_scanned']+=int(measured>len(x))
        event.update(j.to_bytes(4,'little')+len(x).to_bytes(4,'little')+x+root.mark+bytes([decision]))
        maxdepth=max(maxdepth,root.height)
        rows.append(dict(mode=category,block=j,updated=len(x),checkpoint_bytes=measured,accepted=decision,
                    version=root.mark.hex(),ns=stamp))
    assert len(feed)==192 and root.mark==base.mark
    for earlier,h in old:
        assert hashlib.sha256(materialize(earlier)).hexdigest()==h
        counts['retained_versions']+=1
    assert task.audit(root)
    # A full replacement, outside the sparse score.
    elapsed=[]
    for _ in range(3):
        t=time.perf_counter_ns();previous=task.create(active)
        elapsed.append(time.perf_counter_ns()-t)
        assert root.mark==previous.mark and root.action==previous.action
    metrics={k:percentiles(v)for k,v in cost.items()}
    for k in ('full','scan','checkpoint','decode'):
        metrics[k]['p95_ratio_to_persistent']=metrics[k]['p95_us']/metrics['persistent']['p95_us']
    status=dict(under_ms=metrics['persistent']['p95_us']<1000.,ratio=metrics['full']['p95_ratio_to_persistent']>=5. if size>=1024*1024 else None)
    file=RAW/(name+'-'+str(size)+'-timeline.json')
    if not file.exists():put(file,rows)
    else:
        saved=load(file)
        for a,b in zip(rows,saved,strict=True):
            for k in a:
                if k!='ns':assert a[k]==b[k]
    return dict(versions=event.hexdigest(),history=sha(file),clock=metrics,counts=counts,setup=setup,
               rebuild=percentiles(elapsed),peak_mib=psutil.Process().memory_info().peak_wset/2**20,checks=status,
               longest_checkpoint=max(x['checkpoint_bytes']for x in rows),depth=maxdepth,
               by_kind={k:{i:percentiles(x)for i,x in v.items()}for k,v in modes.items()})

def main(repeat):
    setup=environment()
    put(D/'bench-lock.json',setup)
    records={}
    for name in NAMES:
        kernel=load_checked(name)
        for size in SIZES:
            key=name+'-'+str(size)
            file=RAW/('timing-'+key+'.json')
            if repeat or not file.exists():
                result=run(name,size,kernel)
                if file.exists():assert load(file)['row']['versions']==result['versions']
                else:put(file,dict(lock=sha(D/'bench-lock.json'),row=result))
            entry=load(file)
            assert entry['lock']==sha(D/'bench-lock.json')
            records[key]=v=entry['row']
            print(key,v['counts']['cases'],[round(v['clock'][k]['p95_us'],1)for k in ('decode','full','checkpoint','persistent')],
                  v['checks'],flush=True)
    put(D/'speed.json',dict(groups=records,inputs=sha(D/'bench-lock.json')))
if __name__=='__main__':
    assert __debug__ and sys.argv[1:] in ([],['--repeat'])
    main(bool(sys.argv[1:]))
