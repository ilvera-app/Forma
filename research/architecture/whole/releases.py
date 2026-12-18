"""Pin public, data-only source objects for two new research comparisons."""
import hashlib,json,urllib.request,urllib.error,time,re,sys,http.client
from pathlib import Path
from collections import defaultdict,Counter
HERE=Path(__file__).resolve().parent
def get(path,limit):
    assert path.startswith(('https://api.github.com/','https://raw.githubusercontent.com/','https://huggingface.co/'))
    for i in range(5):
        try:
            with urllib.request.urlopen(path,timeout=60)as response:r=response.read(limit+1)
            assert len(r)<=limit
            return r
        except (urllib.error.URLError,TimeoutError,ConnectionError,http.client.IncompleteRead) as e:
            if isinstance(e,urllib.error.HTTPError)and e.code in (401,403,404):raise
            if i>=4:raise
            time.sleep(2**i)
def hashbytes(data):return hashlib.sha256(data).hexdigest()
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def load(p):return json.loads(p.read_bytes())
def put(p,x):
    payload=json.dumps(x,ensure_ascii=True,allow_nan=False,sort_keys=True,separators=(',',':'))
    if p.exists():assert p.read_text()==payload,p
    else:
        with p.open('x')as f:f.write(payload)
def verified(folder,local,url,length,ident,use_lfs=False):
    assert 0<length<20_000_000 and re.fullmatch(r'[-\w.]+',local)
    file=folder/local
    data=file.read_bytes() if file.exists() else get(url,length)
    assert len(data)==length
    h=hashbytes(data)
    if use_lfs:assert h==ident
    else:assert hashlib.sha1(b'blob '+str(length).encode()+b'\0'+data).hexdigest()==ident
    if not file.exists():
        with file.open('xb') as f:f.write(data)
    return dict(url=url,bytes=length,digest=h)
def github(folder,repo,rev,predicate):
    listing=folder/'github.json'
    if not listing.exists():
        if repo=='Cwendkuuni/CoReEval':
            objects=json.loads(get('https://api.github.com/repos/'+repo+'/contents/Datasets?ref='+rev,1_000_000))
        else:
            content=json.loads(get('https://api.github.com/repos/'+repo+'/git/trees/'+rev+'?recursive=1',4_000_000))
            assert content['sha']==rev and not content.get('truncated')
            objects=content['tree']
        put(listing,[x for x in objects if predicate(x['path'])])
    results={}
    for m in load(listing):
        path=m['path']
        assert predicate(path)
        key=Path(path).name
        results[key]=verified(folder,key,'https://raw.githubusercontent.com/'+repo+'/'+rev+'/'+path,m['size'],m['sha'])
    return results

def collect(kind):
    dest=HERE/kind
    raw=dest/'raw';raw.mkdir(exist_ok=True,parents=True)
    if kind=='signed':
        repo='xlangai/spider'
        rev='0c350918f3f29ec754f1181c65cdce76cd6c133c'
        listing=raw/'public.json'
        if not listing.exists():
            obj=json.loads(get('https://huggingface.co/api/datasets/'+repo+'/revision/'+rev+'?blobs=true',1000000))
            assert obj['sha']==rev and not obj['gated']
            put(listing,obj['siblings'])
        src=github(raw,'taoyds/spider','b7b5b8c890cd30e35427348bb9eb8c6d1350ca7c',lambda z:z=='evaluation_examples/examples/tables.json')
        for x in load(listing):
            path=x['rfilename']
            if not re.fullmatch(r'spider/(train|validation)-00000-of-00001\.parquet',path):continue
            key=path.split('/')[-1].split('-')[0]+'.parquet'
            ident=x['lfs']['sha256'] if 'lfs'in x else x['blobId']
            src[key]=verified(raw,key,'https://huggingface.co/datasets/'+repo+'/resolve/'+rev+'/'+path,x['size'],ident,'lfs'in x)
        assert len(src)==3
    elif kind=='readability':
        src=github(raw,'Cwendkuuni/CoReEval','68e8636c2817c4a727ff3a1d4de481167dfa2ece',
            lambda z:re.fullmatch(r'Datasets/(Buse|Dorn|Scalabrino)_(java|cuda|python)_(Code|Test)\.json',z))
        assert len(src)==8
    else:raise ValueError(kind)
    put(dest/'source.json',dict(files=src,protocol=sha(dest/'protocol.md'),loader=sha(HERE/'releases.py')))
    print(kind,list(src),flush=True)

if __name__=='__main__':
    assert __debug__
    for name in sys.argv[1:]:collect(name)
