"""Compress the public matrices in transit. Authenticate against the pinned tree before saving."""
from catalog import *
import io,gzip,urllib.request,urllib.error,http.client
def fetch(group,entry):
    path=RAW/entry['path']
    if path.exists():return
    assert path.parent==RAW and re.fullmatch(r'[A-Za-z]+\.[0-9]+f\.big\.all\.Matrix\.csv',path.name)
    n=entry['size']
    assert 0<n<80_000_000 and entry['type']=='blob'
    url=BASE+'resources/matrices/'+group+'/'+path.name
    request=urllib.request.Request(url,headers={'Accept-Encoding':'gzip'})
    for attempt in range(5):
        try:
            with urllib.request.urlopen(request,timeout=60)as resp:
                assert resp.status==200
                buf=resp.read(n+1)
                if resp.headers.get('Content-Encoding')=='gzip':
                    with gzip.GzipFile(fileobj=io.BytesIO(buf))as z:data=z.read(n+1)
                else:data=buf
            break
        except (urllib.error.URLError,TimeoutError,ConnectionError,http.client.IncompleteRead,EOFError)as err:
            if attempt==4 or isinstance(err,urllib.error.HTTPError)and err.code in (403,404,401):raise
            time.sleep(2**attempt)
    assert len(data)==n and hashlib.sha1(b'blob '+str(n).encode()+b'\0'+data).hexdigest()==entry['sha'],path.name
    tmp=path.with_suffix('.partial')
    tmp.write_bytes(data)
    tmp.replace(path)
    return len(buf)

def acquire(groups):
    listing=inventory()
    assert listing['method']==sha(HERE/'catalog.py')and listing['protocol']==sha(HERE/'protocol.md')
    for s in groups:
        started=time.perf_counter()
        total=0
        with concurrent.futures.ThreadPoolExecutor(max_workers=2)as pool:
            for i,k in enumerate(pool.map(lambda x:fetch(s,x),listing['groups'][s])):
                total+=k or 0
                if i%20==0:print(s,i+1,'read',round(total/1e6,3),'MB',round(time.perf_counter()-started,2),flush=True)
        obtain([s])
if __name__=='__main__':
    assert __debug__
    acquire(dict(dev=DEV,test=TEST)[sys.argv[1]])
