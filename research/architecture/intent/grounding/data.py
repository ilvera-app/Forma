"""Read only pinned public parquet data. No repository code is run."""
import json,re,sys,random,hashlib,subprocess
from fetch import D,file,sources
sys.path.insert(0,str(D/'.deps'))
import duckdb
SEED=4417
def archive():
    target=D/'archive.parquet'
    if not target.is_file():
        for ref in (sources['train'][1],'main'):
            if not subprocess.call(['curl.exe','-fsSL','--max-time','90','-o',str(target),
                'https://huggingface.co/datasets/princeton-nlp/SWE-bench/resolve/'+ref+'/data/test-00000-of-00001.parquet']):break
    assert hashlib.sha256(target.read_bytes()).hexdigest()=='db4f70ef735b3162c74801ddcdf8d7bae8d704193788c6d844f898c20b571cbb'
    return target
def reader():
    db=duckdb.connect(config={'threads':2})
    for name,p in [('official',file('train')),('verified',file('test')),('historical',archive())]:
        db.read_parquet(str(p)).create_view(name)
    return db
def sanitize(t):
    return re.sub(r'https?://\S+|#\d+|\b[0-9a-f]{12,}\b',' ',t,flags=re.I)
def datasets():
    db=reader()
    data={}
    for name,limit in [('official',96),('historical',120),('verified',None)]:
        clause='' if not limit else """where instance_id not in (select instance_id from verified)
            and problem_statement not in (select problem_statement from verified)
            and patch not in (select patch from verified)"""
        repos=[row[0] for row in db.execute(f'select distinct repo from {name} order by repo').fetchall()]
        groups={}
        for repo in repos:
            q=f"""select instance_id,left(problem_statement,32768),left(patch,32768),left(test_patch,32768),FAIL_TO_PASS,PASS_TO_PASS from {name}
                  {clause} {'and' if clause else 'where'} repo=? order by md5(instance_id || '4417')"""
            rows=db.execute(q+(' limit '+str(limit) if limit else ''),[repo]).fetchall()
            if len(rows)<2:continue
            bank=[]
            for ident,statement,patch,tests,fail,passing in rows:
                fail=json.loads(fail); passing=json.loads(passing)
                rng=random.Random('4417'+ident)
                controls=rng.sample(passing,min(len(passing),len(fail)))
                bank.append(dict(key=ident,q=sanitize(statement),patch=sanitize(patch),tests=sanitize(tests),
                    fail=sanitize(' '.join(fail)),passing=sanitize(' '.join(controls)),
                    n_fail=len(fail),n_control=len(controls)))
            groups[repo]=bank
        data[name]=groups
    db.close()
    assert not (set(data['official'])&set(data['verified']))
    assert sum(map(len,data['verified'].values()))==499
    return data
