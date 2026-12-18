"""Second intervention implementation: replace the IR expression by (original call, literal)."""
from collect import units,here,p,inputs,shutil,subprocess,json,os,collections
import time
extra=collections.defaultdict(list)
for line in (here/'observations.jsonl').read_text(encoding='utf8').splitlines():
    d=json.loads(line)
    extra[d['id']].append(d)
totals=collections.Counter()
def check(batch):
    job=json.dumps(dict(units=batch,inputs=inputs)).encode()
    cmd=[shutil.which('node'),'--permission','--allow-fs-read='+str(p),'--allow-fs-read='+str(here/'audit.cjs'),'--max-old-space-size=400','--disable-warning=SecurityWarning',str(here/'audit.cjs')]
    proc=subprocess.run(cmd,cwd=here,input=job,capture_output=True,timeout=40,env={'SystemRoot':os.environ.get('SystemRoot','C:/Windows'),'NODE_ENV':'test', 'UV_THREADPOOL_SIZE':'1'})
    if proc.returncode:raise RuntimeError(proc.stderr[:500])
    out=json.loads(proc.stdout)
    ex=out.pop('examples')
    if ex:print('mismatch',str(ex)[:250])
    totals.update(out)
tick=time.monotonic(); batch=[]
for u in units():
    if u['id'] not in extra:continue
    u['check']=extra[u['id']]
    batch.append(u)
    if len(batch)==80:
        check(batch);batch=[]
if batch:check(batch)
print(totals,'seconds',round(time.monotonic()-tick,2))
assert totals['units']==len(extra) and totals['tests']==sum(len(d['pairs'])*2 for group in extra.values() for d in group)
assert totals['disagree']==0 and totals['failed']==0
