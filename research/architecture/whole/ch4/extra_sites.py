"""Select four unrated builds per client before rendering. No study grades, models or predictions."""
from scripts import *
def split():
    forbid=inventory()
    out=query('select task_slug,model_id from outputs')
    jobs={}
    for job in sorted({p[0]for p in out}):
        possible=[p for p in out if p[0]==job and p not in forbid]
        jobs[job]=[x[1] for x in sorted(possible,key=lambda p:hashbytes(('reviewer-2679|'+repr(p)).encode()))[:4]]
    assert len(jobs)==12 and all(len(v)==4 for v in jobs.values())
    put(P/'unrated.json',jobs)
    return {(job,k) for job,models in jobs.items() for k in models}
def retrieve():
    choices=split()
    manifest=listing()
    wanted=[r for k,r in manifest.items() if k.startswith('outputs/')and tuple(k.split('/')[1:3])in choices
           and Path(k).suffix.lower()in SUFFIX|{'.js','.mjs','.json','.txt','.eot'}]
    print('review candidates',len(choices),'files',len(wanted),'MB',sum(x['size']for x in wanted)/1.e6,flush=True)
    records={};errors={}
    def one(row):
        try:return download(row)
        except (urllib.error.URLError,ConnectionError,TimeoutError,AssertionError)as e:
            errors[row['rfilename']]=str(e)[:120]
            return None
    with ThreadPoolExecutor(max_workers=4)as pool:
        for i,pair in enumerate(pool.map(one,wanted)):
            if pair:records[pair[0]]=pair[1]
            if (i+1)%200==0:print('linked',i+1,'unavailable',len(errors),flush=True)
    if errors:print(list(errors.items())[:5]);raise RuntimeError('missing files')
    docs={k:r for k,r in records.items() if len(k.split('/'))==4 and k.endswith('/index.html')}
    assert len(docs)==48
    put(P/'manifest-unrated.json',records)
    put(P/'manifest-review-roots.json',docs)
if __name__=='__main__':
    assert __debug__
    retrieve()
