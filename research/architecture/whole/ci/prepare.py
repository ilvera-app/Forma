"""Custodian process. Build sorted jobs and a separate stream of observations for each split."""
from source import D,RAW,sha,Counter,defaultdict,json,sys
import numpy as np,csv,hashlib,time,os
sys.path.insert(0,str(D.parents[1]/'intent/independent/vendor'))
import duckdb
R=RAW/'records'
DATA=RAW/'corpus'

def load(p):return json.loads(p.read_bytes())
def put(p,x):
    if p.exists():assert load(p)==x,p
    else:p.write_text(json.dumps(x,indent=2,ensure_ascii=True))

def bundles():
    m=load(D/'source.json')['files']
    projects=sorted([f[:-4] for f in m if f.count('@')==1 and f[:-4]==m[f]['archive'].split('/')[1]],key=lambda k:m[k+'.csv']['size'])
    assert len(set(projects))==20
    groups=defaultdict(list)
    for j,k in enumerate(projects):
        fold=['fit','A','dev','B','fit'][j%5]
        if fold in 'AB' and (j//5)%2:fold='AB'[fold=='A']
        groups[fold].append(k)
    return dict(groups)

def dataset(con,project):
    out=DATA/project
    out.mkdir(exist_ok=True,parents=True)
    job=R/(project+'.csv')
    patch=R/(project+'-patches.csv')
    con.execute("DROP TABLE IF EXISTS t")
    con.execute("""CREATE TEMP TABLE t AS SELECT try_cast(travisJobId as BIGINT) j,trim(testName) t,
        try_cast("count" as INTEGER) n,try_cast(skipped as INTEGER) s,
        try_cast(failures as INTEGER) f,try_cast(errors as INTEGER) e
        FROM read_csv(?, header=true, delim=',', all_varchar=true,null_padding=false,quote='"', parallel=false)""",[str(job)])
    raw,alljobs,unknown=con.execute("""SELECT count(*),count(distinct j),count(*) filter(
        where j is null or n is null or s is null or e is null or f is null or t is null)
        FROM t""").fetchone()
    con.execute("CREATE OR REPLACE TEMP VIEW active AS SELECT * from t where j>0 and n>s and t<>'' and e>=0 and f>=0 and s>=0")
    count,kept=con.execute('select count(*), count(distinct j) from active').fetchone()
    # Do not let final labels, test order, execution times or test counts choose the retained job.
    labels=con.execute('SELECT DISTINCT j FROM active ORDER BY j').fetchnumpy()['j']
    available=set(map(int,labels))
    wanted=con.execute('SELECT c.j,c.id from commits c SEMI JOIN (SELECT DISTINCT j from active) a ON c.j=a.j').fetchall()
    mapping=defaultdict(set)
    for j,h in wanted:
        if h:mapping[j].add(h)
    patches=defaultdict(set)
    with patch.open(encoding='utf8',errors='replace',newline='') as stream:
        read=csv.reader(stream)
        assert next(read)==['sha','name']
        for r in read:
            if len(r)>=2 and r[1]:patches[r[0]].add(','.join(r[1:]))
    seen=set()
    jobs=[]
    totals=Counter()
    for i in sorted(available):
        ids=tuple(sorted(mapping[i]))
        if not ids:totals['no_observed_commit']+=1;continue
        if ids in seen:totals['repeat']+=1;continue
        seen.add(ids)
        paths=sorted({f for h in ids for f in patches.get(h,())})
        if not paths:totals['no_identifiable_path']+=1;continue
        if any(not patches.get(h) for h in ids):totals['some_commit_paths_missing']+=1
        jobs.append(dict(job=i,changes=paths,commits=list(ids)))
    assert len(jobs)+totals['no_observed_commit']+totals['repeat']+totals['no_identifiable_path']==kept
    # The integer positions are arbitrary storage keys. Names enter the learner only after observation.
    selected=np.asarray([r['job'] for r in jobs],dtype=np.int64)
    con.execute("DROP TABLE IF EXISTS chosen")
    con.execute("CREATE TEMP TABLE chosen(j bigint primary key)")
    if len(jobs):
        con.execute("INSERT INTO chosen SELECT unnest(?::BIGINT[])",[selected.tolist()])
    tests=[x[0]for x in con.execute('select distinct t from active semi join chosen using (j) order by t').fetchall()]
    con.execute('CREATE OR REPLACE TEMP TABLE names AS SELECT t,cast(row_number() over (order by t)-1 as integer) as k FROM (select distinct t from active semi join chosen using (j))')
    assert [r[0] for r in con.execute('select t from names order by k').fetchall()]==tests
    # Reduce repeated classes deterministically. Write the outcomes to their own file.
    con.execute("""CREATE OR REPLACE TEMP TABLE y AS SELECT a.j, b.k, bool_or(a.f>0 OR a.e>0) as bad
           from active a SEMI JOIN chosen c USING(j) JOIN names b ON a.t=b.t GROUP BY a.j, b.k""")
    matrix=con.execute("SELECT j,k,bad from y order by j,k").fetchnumpy()
    j,k,y=matrix['j'],matrix['k'],matrix['bad']
    assert np.array_equal(np.unique(j),selected) and len(k)==len(y)
    ptr=np.searchsorted(j,selected)
    if len(jobs):assert (np.diff(ptr)>0).all() and ptr[0]==0
    put(out/'public.json',dict(jobs=jobs,tests=tests))
    for filename,a in [('offsets',np.r_[ptr,len(k)].astype(np.int64)),('rosters',k.astype(np.int32)),('observations',y.astype(np.uint8))]:
        file=out/(filename+'.npy')
        if file.exists():assert np.array_equal(np.load(file,allow_pickle=False),a)
        else:np.save(file,a,allow_pickle=False)
    return dict(raw=int(raw),unreadable=int(unknown),no_execution_or_incomplete=int(raw-count),jobs=int(alljobs),with_executions=int(kept),
        counts=dict(totals),usable_jobs=len(jobs),tests=len(tests),observations=len(k),
        data={f.name:sha(f)for f in sorted(out.iterdir())if f.is_file()})

def run():
    assert __debug__
    manifest=load(D/'source.json')['files']
    for name,v in manifest.items():assert v['sha256']==sha(R/name)
    con=duckdb.connect(config={'threads':2,'memory_limit':'1300MB','preserve_insertion_order':False,'temp_directory':str(RAW/'scratch')})
    con.execute("""CREATE TABLE commits AS SELECT tr_job_id::BIGINT as j,git_commit_id as id
       from read_csv(?,header=true,delim=',',all_varchar=true,parallel=false)""",[str(R/'tr_all_built_commits.csv')])
    groups=bundles()
    put(D/'bundles.json',groups)
    reports={}
    for split,records in groups.items():
        for project in records:
            name=DATA/project/'source.json'
            if name.exists():
                result=load(name)
                for f,h in result['data'].items():assert sha(name.parent/f)==h
            else:
                result=dataset(con,project)
                put(name,result)
            reports[project]=result
            print(split,project,result['usable_jobs'],result['observations'],flush=True)
    put(D/'census.json',reports)
    con.close()

if __name__=='__main__':run()
