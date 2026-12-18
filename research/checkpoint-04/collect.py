"""Acquire baseline inputs and archive rows. Process data only via the project's restricted IR worker."""
import gzip,json,hashlib,subprocess,os,shutil,collections,time,pickletools
from pathlib import Path
here=Path(__file__).resolve().parent
guided=here.parents[1]/'fork_az/guided'
p=guided/'proj2'
original=[]
with (guided/'pred1/data.pkl').open('rb') as f:
    f.seek(152100489)
    for op,arg,pos in pickletools.genops(f):
        if op.name=='APPENDS':break
        if op.name=='SHORT_BINUNICODE':original.append(arg)
        else:assert op.name in ('EMPTY_LIST','MEMOIZE','FRAME','MARK')
assert original[0]=='inputs' and len(set(original[1:]))==480
inputs=original[241:305]
stats=collections.Counter()
def units():
    for path in sorted((p/'out').glob('*/read.json.gz')):
        with gzip.open(path,'rt',encoding='utf8') as f:d=json.load(f)
        for r in d['rows']:
            stats['archive']+=1
            g=r.get('graph') or {}
            if not r.get('exact') or len(r.get('real') or [])!=2486:continue
            stats['clean']+=1
            if len(g.get('items',[]))<2:continue
            file=Path(r['file']).resolve()
            assert file.is_relative_to((guided/'g2/units').resolve()) and file.suffix=='.js'
            if file.stat().st_size>100000:continue
            yield dict(pkg=d['pkg'],id=r['id'],name=r['name'],src=file.read_text(encoding='utf8'),ref=r['real'][240:304])
def run(batch):
    job=json.dumps(dict(units=batch,inputs=inputs)).encode()
    cmd=[shutil.which('node'),'--permission','--allow-fs-read='+str(p),'--allow-fs-read='+str(here/'worker.cjs'),'--max-old-space-size=400','--disable-warning=SecurityWarning',str(here/'worker.cjs')]
    try:
        proc=subprocess.run(cmd,cwd=here,input=job,capture_output=True,timeout=20,env={'SystemRoot':os.environ.get('SystemRoot','C:/Windows'),'NODE_ENV':'test'})
        if proc.returncode:raise RuntimeError(proc.stderr[:500])
        out=json.loads(proc.stdout)
    except (subprocess.TimeoutExpired,ValueError,RuntimeError) as err:
        if not stats['done'] and isinstance(err,RuntimeError):raise
        if len(batch)>1:
            run(batch[:len(batch)//2]);run(batch[len(batch)//2:]);return
        stats['failed']+=1;print(batch[0]['id'],str(err)[:160]);return
    stats.update(out['counts'])
    for row in out['rows']:
        sink.write(json.dumps(row)+'\n')
    sink.flush()
if __name__=='__main__':
    tick=time.monotonic();batch=[]
    with (here/'observations.jsonl').open('w',encoding='utf8') as sink:
        for unit in units():
            batch.append(unit)
            if len(batch)==50:
                run(batch);batch=[]
                if stats['done']%250==0:print(stats,flush=True)
        if batch:run(batch)
    print(stats,'seconds',round(time.monotonic()-tick,2))

