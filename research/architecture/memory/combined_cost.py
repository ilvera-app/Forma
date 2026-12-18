"""Equal-output benchmark for the pinned handoff. Run after connected.py."""
from connected import *
import math,statistics,time,psutil

def timed(fn,*args):
    start=time.perf_counter_ns()
    v=fn(*args)
    return v,(time.perf_counter_ns()-start)/1e6

def summary(xs):
    return [round(x,4) for x in (statistics.median(xs),sorted(xs)[math.ceil(.95*len(xs))-1],max(xs))]

def cold(path):
    m=Checkpoints(path)
    a=read(m,m.head())
    assert 'unavailable' not in a,a
    return m,a

def worker(path,size):
    proc=psutil.Process()
    io=proc.io_counters().read_bytes
    (m,base),opening=timed(cold,path)
    assert base==json.loads((D/'handoff.json').read_text())
    h=m.head()
    data={k:[] for k in ['indexed','full','local','broad','evicted','repair']}
    def delta(j):
        n=size if not j else size//4 if j%16==0 else 3
        return {'stress/module'+str((j*37+i)%size):[j,i] for i in range(n)}
    h,setup=timed(m.commit,h,'seed path metadata',delta(0))
    history=[h]
    for j in range(1,129):
        h,cost=timed(m.commit,h,'update '+str(j),delta(j))
        history.append(h)
        data['broad' if j%16==0 else 'local'].append(cost)
        answers=[]
        for full in ([False,True] if j%2 else [True,False]):
            answer,cost=timed(read,m,h,full)
            data['full' if full else 'indexed'].append(cost)
            answers.append(answer)
        assert answers[0]==answers[1]==dict(base,snapshot=h,extra_paths=size)
        assert m.load(h)==m.load(h,full=True)
    m.close()
    (m,final),reopen=timed(cold,path)
    assert final==answers[0]
    for old in history[::16]:
        m.cache.clear()
        a,cost=timed(read,m,old)
        data['evicted'].append(cost)
        assert a==read(m,old,True)==dict(base,snapshot=old,extra_paths=size)
    for old in history[::16]:
        with m.db:m.db.execute('delete from snapshots')
        m.cache.clear()
        count=m.repairs
        a,cost=timed(read,m,old)
        assert a==dict(base,snapshot=old,extra_paths=size) and m.repairs>count
        data['repair'].append(cost)
    m.close()
    result=dict(paths=size,updates=128,open_ms=opening,seed_ms=setup,reopen_ms=reopen,
        times_ms={k:summary(v) for k,v in data.items()},sample_counts={k:len(v) for k,v in data.items()},
        disk_bytes=path.stat().st_size,process_read_bytes=proc.io_counters().read_bytes-io,
        peak_mib=proc.memory_info().peak_wset/2**20)
    result['passed']=max(opening,reopen)<5000 and result['peak_mib']<512 and statistics.median(data['indexed'])<100
    print(json.dumps(result),flush=True)

if __name__=='__main__':
    check_plan()
    if len(sys.argv)>1:worker(Path(sys.argv[1]),int(sys.argv[2]))
    else:
        results=[]
        for size in (1000,5000):
            with tempfile.TemporaryDirectory() as tmp:
                path=Path(tmp)/'trial'
                copy_store(D/'connected.sqlite',path)
                result=json.loads(subprocess.check_output([sys.executable,'-B',__file__,str(path),str(size)]))
                print(result,flush=True)
                results.append(result)
        (D/'combined_cost.json').write_text(json.dumps(results,indent=2))
        assert all(r['passed'] for r in results)
