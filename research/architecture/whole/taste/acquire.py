"""Pin human ratings, anonymous screen IDs and package boundaries before measuring anything."""
from pathlib import Path
import urllib.request,urllib.error,hashlib,json,csv,sys,time,re,concurrent.futures,io
from collections import Counter,defaultdict
D=Path(__file__).resolve().parent
RAW=D/'raw'
RAW.mkdir(exist_ok=True)
sys.path.insert(0,str(D.parents[1]/'intent/independent/vendor'))
ANNOTATIONS='adc92136cdaecf6a5c8bb85af08594dd9271eb00'
IMAGES='Voxel51/rico'
APPS='creative-graphic-design/Rico'

def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def get(url,size=60000000):
    for attempt in range(5):
        try:
            with urllib.request.urlopen(url,timeout=45) as f:
                data=f.read(size+1)
            assert len(data)<=size
            return data
        except (urllib.error.URLError,TimeoutError) as e:
            if isinstance(e,urllib.error.HTTPError) and e.code in (401,403,404):raise
            if attempt==4:raise
            time.sleep(2**attempt)
def load(p):return json.loads(p.read_bytes())
def put(p,x):
    if p.exists():assert load(p)==x,p
    else:p.write_text(json.dumps(x,indent=1,sort_keys=True))
def repository(repo):
    path=RAW/(repo.split('/')[0]+'.json')
    if not path.exists():
        info=json.loads(get('https://huggingface.co/api/datasets/'+repo+'?blobs=true'))
        assert not info['gated'] and not info['private']
        put(path,dict(revision=info['sha'],files={r['rfilename']:r for r in info['siblings']}))
    return load(path)
def retrieve(repo,meta,name,out):
    expected=meta['files'][name]
    assert expected['size']<12<<20
    if not out.exists():
        uri='https://huggingface.co/datasets/'+repo+'/resolve/'+meta['revision']+'/'+name
        data=get(uri,expected['size'])
    else:data=out.read_bytes()
    assert len(data)==expected['size']
    if 'lfs' in expected:assert hashlib.sha256(data).hexdigest()==expected['lfs']['sha256']
    else:assert hashlib.sha1(f'blob {len(data)}\0'.encode()+data).hexdigest()==expected['blobId']
    if not out.exists():
        with out.open('xb') as f:f.write(data)
def ratings():
    path=RAW/'uicrit.csv'
    if not path.exists():
        body=get('https://raw.githubusercontent.com/google-research-datasets/uicrit/'+ANNOTATIONS+'/uicrit_public.csv')
        meta=json.loads(get('https://api.github.com/repos/google-research-datasets/uicrit/contents/uicrit_public.csv?ref='+ANNOTATIONS))
        assert hashlib.sha1(f'blob {len(body)}\0'.encode()+body).hexdigest()==meta['sha']
        with path.open('xb') as f:f.write(body)
    with path.open(encoding='utf-8-sig',newline='') as f:
        yield from csv.DictReader(f)

def index():
    import duckdb
    entries=list(ratings())
    print(list(entries[0]),len(entries),flush=True)
    ids=Counter(int(r['rico_id']) for r in entries)
    meta=repository(APPS)
    table=RAW/'apps.parquet'
    retrieve(APPS,meta,'data/metadata-00000-of-00001.parquet',table)
    fields=duckdb.read_parquet(str(table))
    print(fields.columns,flush=True)
    mapping=defaultdict(set)
    for i,app in fields.project('ui_number,app_package_name').fetchall():
        if i in ids:mapping[i].add(app)
    images=repository(IMAGES)
    paths=defaultdict(list)
    for f in images['files']:
        match=re.fullmatch(r'data/(?:[^/]+/)*([0-9]+)\.(?:png|jpg|jpeg)',f)
        if match and int(match[1]) in ids:paths[int(match[1])].append(f)
    found={i:dict(package=next(iter(mapping[i])),image=paths[i][0]) for i in ids if len(mapping[i])==len(paths[i])==1}
    print(len(ids),len(mapping),len(paths),len(found),len({o['package'] for o in found.values()}),meta['revision'],images['revision'],flush=True)
    put(RAW/'screens.json',{str(k):v for k,v in found.items()})
    put(D/'sources.json',dict(ratings_version=ANNOTATIONS,ratings_file=sha(RAW/'uicrit.csv'),images=images['revision'],
      apps=meta['revision'],metadata_sha=sha(table),records=len(ids),ratings=len(entries),mapped=len(found),
      coverage=sha(RAW/'screens.json'),eligible_bytes=sum(images['files'][x['image']]['size'] for x in found.values())))

def collect():
    folder=RAW/'screens'
    folder.mkdir(exist_ok=True)
    ids=load(RAW/'screens.json')
    assert sha(RAW/'screens.json')==load(D/'sources.json')['coverage']
    meta=repository(IMAGES)
    def one(name):
        out=folder/(name+'.image')
        retrieve(IMAGES,meta,ids[name]['image'],out)
        return name,sha(out)
    digests={}
    with concurrent.futures.ThreadPoolExecutor(3) as pool:
        for i,(ident,value) in enumerate(pool.map(one,sorted(ids))):
            digests[ident]=value
            if i%100==0:print('verified files',i+1,flush=True)
    put(RAW/'verified.json',digests)

if __name__=='__main__':
    assert __debug__
    if '--collect' in sys.argv:collect()
    else:index()
