"""Additional timing study, 64 seeded units."""
from collect import units,here,p,inputs,shutil,subprocess,json,os,collections
import time
extra=collections.defaultdict(list)
for line in (here/'observations.jsonl').read_text(encoding='utf8').splitlines():
    d=json.loads(line)
    extra[d['id']].append(d)
totals=collections.Counter()
def check(batch):
    job=json.dumps(dict(units=batch,inputs=inputs)).encode()
    cmd=[shutil.which('node'),'--permission','--allow-fs-read='+str(p),'--allow-fs-read='+str(here/'timing.cjs'),'--max-old-space-size=400','--disable-warning=SecurityWarning',str(here/'timing.cjs')]
    proc=subprocess.run(cmd,cwd=here,input=job,capture_output=True,timeout=40,env={'SystemRoot':os.environ.get('SystemRoot','C:/Windows'),'NODE_ENV':'test', 'UV_THREADPOOL_SIZE':'1'})
    if proc.returncode:raise RuntimeError(proc.stderr[:500])
    out=json.loads(proc.stdout)
    print(json.dumps(out,indent=2))
import random
selected=set(random.Random(778).sample(sorted(extra),64))
batch=[]
for u in units():
    if u['id'] not in selected:continue
    u['check']=extra[u['id']][:1]
    batch.append(u)
assert len(batch)==64
check(batch)
