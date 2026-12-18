"""Pin inert input data for a transfer test on complete design briefs. Keep user votes sealed."""
from supply import *
from urllib.parse import quote
from collections import Counter
import urllib.error,unicodedata,re
R='contralabs/Frontier-Design-Benchmark'
REV='79a245ddfb2bdebfd83ba0d9db2103942de06fa0'
P=CACHE/'front'
ASSETS=P/'static'
SUFFIX={'.html','.css','.woff2','.woff','.ttf','.jpg','.jpeg','.png','.webp','.avif','.svg','.ico','.gif'}
TABLES={'data/briefs.parquet','data/outputs.parquet','data/votes.parquet','data/rubric_scores.parquet'}
def listing():
    P.mkdir(exist_ok=True,parents=True)
    if not (P/'index.json').exists():
        z=json.loads(get('https://huggingface.co/api/datasets/'+R+'/revision/'+REV+'?blobs=true',8000000))
        assert z['sha']==REV and not z['gated']
        put(P/'index.json',z['siblings'])
    return {r['rfilename']:r for r in load(P/'index.json')}
def download(row):
    name=row['rfilename']
    key=Path(name).name if name in TABLES or name=='README.md'else hashbytes(name.encode())+Path(name).suffix.lower()
    data=P if name in TABLES or name=='README.md' else ASSETS
    lfs=row.get('lfs',{})
    url='https://huggingface.co/datasets/'+R+'/resolve/'+REV+'/'+quote(name,safe='/')
    return name,verified(data,key,url,row['size'],lfs.get('sha256',row['blobId']),bool(lfs))|dict(local=key)
def tables():
    rows=listing()
    put(P/'tables.json',dict(download(rows[k]) for k in sorted(TABLES|{'README.md'})))
def query(sql):
    sys.path.insert(0,str(ROOT.parents[1]/'intent/independent/vendor'))
    import duckdb
    for name,rec in load(P/'tables.json').items():
        assert sha(P/rec['local'])==rec['digest']
    with duckdb.connect(':memory:',config={'threads':1,'preserve_insertion_order':True})as con:
        for name in ('briefs','outputs','votes','rubric_scores'):
            con.read_parquet(str(P/(name+'.parquet'))).create_view(name)
        return con.execute(sql).fetchall()
def inventory():
    cases=query('select brief_id, model_a,model_b, output_a_id,output_b_id from votes join briefs using(brief_id) where brief_public')
    refs=query('select brief_id,task_slug from briefs where brief_public')
    jobs=dict(refs)
    items=set((jobs[k],m) for k,a,b,*_ in cases for m in (a,b))
    allowed=set((site,model)for site,model in query('select task_slug,model_id from outputs'))
    print('pairs/sites/briefs/unknown',len(cases),len(items),len(set(k for k,*v in cases)),len(items-allowed),Counter(k for k,*_ in cases))
    print('public models',len(allowed),'sample',list(sorted(allowed))[:1])
    print('models per rated brief',Counter(k for k,m in items))
    print('reference build multiplicity',len({a for k,m,n,a,b in cases}|{b for k,m,n,a,b in cases}))
    assert items<=allowed
    return items
def assets(mode):
    rows=listing()
    ASSETS.mkdir(exist_ok=True,parents=True)
    if mode=='all':items=set(query('select task_slug,model_id from outputs'))
    else:items=inventory()
    def eligible(name):
        parts=name.split('/')
        if parts[0]!='outputs' or len(parts)<4 or (parts[1],parts[2])not in items:return False
        return name.endswith('/index.html')and len(parts)==4 if mode=='roots'else Path(name).suffix.lower()in SUFFIX
    todo=[rows[n]for n in rows if eligible(n)]
    print(mode,'objects',len(todo),'MB',sum(x['size']for x in todo)/1.e6,flush=True)
    errors={}
    def one(row):
        try:return download(row)
        except (urllib.error.URLError,ConnectionError,TimeoutError,AssertionError)as e:
            errors[row['rfilename']]=str(e)[:120]
            return None
    results={}
    with ThreadPoolExecutor(max_workers=4)as pool:
        for j,r in enumerate(pool.map(one,todo)):
            if r:results[r[0]]=r[1]
            if j%200==199:print('inputs',j+1,len(errors),flush=True)
    if errors:
        print(len(errors),list(errors.items())[:3])
        raise RuntimeError('missing files')
    put(P/('manifest-'+mode+'.json'),results)
    print(mode,'verified',len(results))
if __name__=='__main__':
    assert __debug__
    for cmd in sys.argv[1:]:
        if cmd=='tables':tables()
        elif cmd=='cases':inventory()
        elif cmd in ('rated','roots','all'):assets(cmd)
        else:raise ValueError(cmd)
