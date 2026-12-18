from pathlib import Path
import sys,os,sqlite3,json,time,random,statistics,subprocess,tempfile,psutil
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent))
import bridge
from store import *
from checkpoint import Checkpoints
assert __debug__ and digest((D/'protocol.md').read_bytes()).upper()==(D/'protocol.sha256').read_text().strip()
psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
modes={'original':None,'raw':(1,False),'packed':(1,True),'k32':(32,True),'k128':(128,True)}
def connect(path,mode,create):
    return Memory(path,create) if mode=='original' else Checkpoints(path,create,*modes[mode])
def traces(kind):
    if kind=='flask':
        db=sqlite3.connect(bridge.ARCHIVE.as_uri()+'?mode=ro',uri=True)
        old={}
        seen=set()
        for rev,s in db.execute('select rev,tree from revisions order by n'):
            tree=json.loads(s)
            delta={};blobs=[]
            for name in sorted(tree.keys()|old.keys()):
                if tree.get(name)==old.get(name):continue
                if name in tree:
                    mode,h=tree[name]
                    b=bridge.read_blob(db,h)
                    if h not in seen:blobs.append(b);seen.add(h)
                    delta[name]=[mode,digest(b)]
                else:delta[name]=None
            yield rev,delta,blobs
            old=tree
        db.close()
    else:
        rng=random.Random(130312)
        size,n={'s1':(1000,256),'s5':(5000,512)}[kind]
        for j in range(n):
            num=size if j==0 else size//4 if j%64==0 else 3
            changes={f'src/dir{i%23}/mod{i}.py':[i,j,rng.getrandbits(52)] for i in rng.sample(range(size),num)}
            yield str(j),changes,[]
def timing(xs):
    return [round(f,5) for f in (statistics.median(xs),sorted(xs)[int(.95*(len(xs)-1))],max(xs))] if xs else []
def now():return time.perf_counter_ns()
def ms(t):return (now()-t)/1e6
def worker(path,mode,kind,stage):
    process=psutil.Process()
    t=now()
    m=connect(path,mode,stage=='build')
    opened=ms(t)
    info={}
    if stage=='build':
        head=None
        local=[];wide=[];ids=[]
        for reason,delta,blobs in traces(kind):
            t=now()
            head=m.commit(head,reason,delta,blobs=blobs)
            cost=ms(t)
            if ids:(wide if len(delta)>20 else local).append(cost)
            else:info['initial']=cost
            ids.append(head)
        info.update(local=timing(local),wide=timing(wide),cache=len(m.cache),count=len(ids),head=head,
                    maps=m.db.execute('select count(*) from snapshots').fetchone()[0])
        path.with_suffix('.ids').write_text(json.dumps(ids))
    else:
        info['open']=opened
        ids=json.loads(path.with_suffix('.ids').read_text())
        assert m.head()==ids[-1]
        rng=random.Random(7311)
        selected=set(rng.sample(range(len(ids)),100))
        expected={};content=set();queries=[]
        for i,(reason,delta,blobs) in enumerate(traces(kind)):
            expected.update(delta)
            for blob in blobs:
                h=digest(blob)
                if h not in content:assert m.bytes(h)==blob
                content.add(h)
            if i in selected:
                k=rng.choice(sorted(expected))
                queries.append((ids[i],k,expected[k]))
        rng.shuffle(queries)
        cold=[];hot=[];whole=[]
        for h,k,x in queries:
            m.cache.clear()
            t=now();v=m.get(h,k);cold.append(ms(t))
            assert v==x
            t=now();v=m.get(h,k);hot.append(ms(t))
            assert v==x
        info.update(cold=timing(cold),warm=timing(hot),blobs=len(content))
        # Reread whole maps on identical random snapshots. Bound the heavy case to ten.
        for h,k,x in queries[:10]:
            m.cache.clear()
            t=now();refs=m.load(h);whole.append(ms(t))
            assert refs[k]==digest(encode(x))
        info.update(whole=timing(whole))
        t=now()
        baseline=m.load(ids[-1],full=True)
        info['replay']=ms(t)
        assert baseline=={k:digest(encode(v)) for k,v in expected.items()}
        # Independent running reconstruction for every persisted event.
        refs={};prior=None
        for i,(reason,delta,_) in enumerate(traces(kind)):
            writes={k:digest(encode(v)) for k,v in delta.items()}
            assert ids[i]==digest(encode([prior,'main',reason,writes]))
            refs.update(writes)
            if mode=='original':
                actual=json.loads(m.db.execute('select content from snapshots where id=?',(ids[i],)).fetchone()[0])
            elif m._is_checkpoint(i+1):
                actual=m.load(ids[i])
            else:
                actual.update(json.loads(m.db.execute('select writes from events where id=?',(ids[i],)).fetchone()[0]))
            assert refs==actual
            prior=ids[i]
        info['validated']=len(ids)
    m.close()
    info['peak']=process.memory_info().peak_wset
    info['bytes']=path.stat().st_size
    print(json.dumps(info))
def execute():
    results=[]
    for kind in ('flask','s1','s5'):
        for mode in modes:
            with tempfile.TemporaryDirectory() as tmp:
                path=Path(tmp)/'case.db'
                record=dict(kind=kind,mode=mode)
                for stage in ['build','read']:
                    out=subprocess.check_output([sys.executable,'-B',__file__,str(path),mode,kind,stage],text=True)
                    record[stage]=json.loads(out)
                    print(kind,mode,stage,record[stage]['bytes'],record[stage].get('open',''),flush=True)
                results.append(record)
                (D/'numbers.json').write_text(json.dumps(results,indent=2))
    for k in ('flask','s1','s5'):
        assert len({r['build']['head'] for r in results if r['kind']==k})==1
if __name__=='__main__':
    if len(sys.argv)>1:worker(Path(sys.argv[1]),*sys.argv[2:])
    else:execute()
