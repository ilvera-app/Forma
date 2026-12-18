"""Mirror data from a single public revision. Verify content ids before reading any image."""
import json,sys,hashlib,time,concurrent.futures,urllib.request,urllib.error,http.client,re
from pathlib import Path
from collections import Counter,defaultdict
D=Path(__file__).resolve().parent
RAW=D/'raw'
RAW.mkdir(exist_ok=True)
sys.path.insert(0,str(D.parents[1]/'intent/independent/vendor'))
REPO='purvanshi/TASTE'
REV='731a7f588d433214c6d864d2e9f47978d91aed6b'
FILES=('README.md','LICENSE','prompts.parquet','assets.parquet','rankings.parquet')
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def get(url,n):
    for attempt in range(5):
        try:
            with urllib.request.urlopen(url,timeout=70) as r:
                reply=r.read(n+1)
            assert len(reply)<=n
            return reply
        except (urllib.error.URLError,TimeoutError,http.client.IncompleteRead,ConnectionError) as e:
            if isinstance(e,urllib.error.HTTPError) and e.code in (401,403,404):raise
            if attempt==4:raise
            time.sleep(2**attempt)
def load(p):return json.loads(p.read_bytes())
def put(p,x):
    if p.exists():assert load(p)==x,p
    else:
        with p.open('x') as out:json.dump(x,out,indent=1,sort_keys=True,allow_nan=False)
def repository():
    f=RAW/'catalog.json'
    if not f.exists():
        rec=json.loads(get('https://huggingface.co/api/datasets/'+REPO+'/revision/'+REV+'?blobs=true',1000000))
        assert not rec['gated'] and rec['sha']==REV and rec['cardData']['license']=='mit'
        put(f,rec['siblings'])
    return {x['rfilename']:x for x in load(f)}
def obtain(info):
    filename=info['rfilename']
    assert filename in FILES or re.fullmatch(r'images/\d+\.(png|jpg|webp|jpeg)',filename)
    n=info['size']
    assert 0<n<40000000
    f=RAW/filename
    f.parent.mkdir(exist_ok=True)
    data=f.read_bytes() if f.exists() else get('https://huggingface.co/datasets/'+REPO+'/resolve/'+REV+'/'+filename,n)
    assert len(data)==n,filename
    h=hashlib.sha256(data).hexdigest()
    if 'lfs' in info:assert h==info['lfs']['sha256']
    else:assert hashlib.sha1(b'blob '+str(n).encode()+b'\0'+data).hexdigest()==info['blobId']
    if not f.exists():
        tmp=f.with_suffix('.partial')
        tmp.write_bytes(data);tmp.replace(f)
    return filename,h
def table(name,cols='*'):
    import duckdb
    assert name in FILES and name.endswith('.parquet')
    assert load(D/'source.json')['tables'][name]==sha(RAW/name)
    with duckdb.connect(':memory:',config={'threads':1,'enable_external_access':True})as con:
        con.execute("SET autoinstall_known_extensions=false")
        con.execute("SET autoload_known_extensions=false")
        r=con.execute('SELECT '+cols+' FROM read_parquet(?)',[str(RAW/name)])
        names=[k[0]for k in r.description]
        return [dict(zip(names,v)) for v in r.fetchall()]
def main(mode):
    src=repository()
    images=[k for k in sorted(src)if k.startswith('images/')]
    assert len(images)==644
    if mode=='tables':
        checks={k:obtain(src[k])[1]for k in FILES}
        put(D/'source.json',dict(tables=checks,repo=REPO,rev=REV,catalog=sha(RAW/'catalog.json'),images=len(images),
                              bytes=sum(src[k]['size']for k in images)))
        import duckdb
        with duckdb.connect(':memory:',config={'threads':1})as con:
            for n in FILES[2:]:
                print(n,con.execute('SELECT * FROM read_parquet(?) LIMIT 0',[str(RAW/n)]).description)
    elif mode=='images':
        record=load(D/'source.json')
        assert record['catalog']==sha(RAW/'catalog.json')
        names={}
        with concurrent.futures.ThreadPoolExecutor(3) as pool:
            for i,(k,h) in enumerate(pool.map(obtain,[src[k] for k in images])):
                names[k]=h
                if i%50==0:print('verified',i+1,flush=True)
        put(RAW/'images.json',names)
        print(len(names),'verified',flush=True)
    else:raise ValueError(mode)
if __name__=='__main__':
    assert __debug__
    main(sys.argv[1])
