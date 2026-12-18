"""Pin non-executable public matrix files and metadata from the published archive."""
from pathlib import Path
import sys,collections,hashlib,time,concurrent.futures,urllib.parse
HERE=Path(__file__).resolve().parent
RAW=HERE/'raw';RAW.mkdir(exist_ok=True)
sys.path.insert(0,str(HERE.parent))
from releases import get,load,put,sha,json,re,hashbytes

PARENT='donghwan-shin/Diversity-aware-Mutation-Testing'
COMMIT='f8d8376e0efe345161f26ff6483a404c8548fe1c'
BASE='https://raw.githubusercontent.com/'+PARENT+'/'+COMMIT+'/'
API='https://api.github.com/repos/'+PARENT+'/git/trees/'
DEV=('Chart','Lang')
TEST=('Closure','Math','Time')
def tree(sha):
    obj=json.loads(get(API+sha,2600000))
    assert obj['sha']==sha and not obj['truncated']
    return {f['path']:f for f in obj['tree']}
def download(base,item):
    name=item['path']
    assert item['type']=='blob' and re.fullmatch(r'[\w.\-]+',name)
    assert 0<item['size']<=128_000_000
    f=RAW/name
    url=BASE+base+urllib.parse.quote(name)
    data=f.read_bytes()if f.exists()else get(url,item['size'])
    assert len(data)==item['size'],name
    assert hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()==item['sha']
    if not f.exists():
        with f.open('xb')as handle:handle.write(data)
    return dict(name=name,url=url,length=len(data),git=item['sha'],sha=hashbytes(data))

def inventory():
    if (HERE/'inventory.json').exists():return load(HERE/'inventory.json')
    top=tree(COMMIT)
    license=download('',top['LICENSE'])
    assert b'MIT License'in (RAW/'LICENSE').read_bytes()
    nxt=tree(top['resources']['sha'])
    mats=tree(nxt['matrices']['sha'])
    report={}
    for s in DEV+TEST:
        data=tree(mats[s]['sha'])
        items=[]
        for k,r in data.items():
            if k.endswith('.csv'):
                assert re.fullmatch(s+r'\.[0-9]+f\.big\.all\.Matrix\.csv',k)
                items.append(dict(path=k,sha=r['sha'],size=r['size'],type=r['type']))
        report[s]=items
        print(s,len(items),round(sum(item['size']for item in items)/1e6,2),max(item['size']for item in items),flush=True)
    obj=dict(repo=PARENT,commit=COMMIT,groups=report,license=license,method=sha(HERE/'catalog.py'),protocol=sha(HERE/'protocol.md'))
    put(HERE/'inventory.json',obj)
    return obj

def obtain(groups):
    listing=inventory()
    assert listing['method']==sha(HERE/'catalog.py')and listing['protocol']==sha(HERE/'protocol.md')
    for s in groups:
        dest=HERE/('source-'+s+'.json')
        if not dest.exists():
            tick=time.perf_counter()
            items=listing['groups'][s]
            files=[]
            with concurrent.futures.ThreadPoolExecutor(max_workers=2)as pool:
                for i,v in enumerate(pool.map(lambda x:download('resources/matrices/'+s+'/',x),items)):
                    files.append(v)
                    if i%16==0:print(s,i+1,len(items),round(time.perf_counter()-tick,2),flush=True)
            put(dest,dict(inventory=sha(HERE/'inventory.json'),files=files))
        manifest=load(dest)
        assert manifest['inventory']==sha(HERE/'inventory.json')
        assert len(manifest['files'])==len(listing['groups'][s])
        print('checked',s,len(manifest['files']),flush=True)
if __name__=='__main__':
    assert __debug__
    obtain({'index':(), 'dev':DEV,'test':TEST}[sys.argv[1]])
