"""Data-only acquisition from the original release. No external program is imported or run."""
from pathlib import Path
import urllib.request,json,hashlib,tarfile,sys,re
D=Path(__file__).resolve().parent
RAW=D/'raw'
RAW.mkdir(exist_ok=True)
VERSION='cffb423077756d04c1bac5bcd45167c86903fbcb'
def load(p):return json.loads(p.read_bytes())
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def get(url,n):
    with urllib.request.urlopen(url,timeout=90) as f:raw=f.read(n+1)
    assert len(raw)<=n
    return raw
def acquire():
    meta=json.loads(get('https://api.github.com/repos/salesforce/WikiSQL/git/trees/'+VERSION,100000))['tree']
    root='https://raw.githubusercontent.com/salesforce/WikiSQL/'+VERSION+'/'
    for name in ('LICENSE','data.tar.bz2'):
        link,=[e for e in meta if e['path']==name]
        file=RAW/name
        data=file.read_bytes() if file.exists() else get(root+name,link['size'])
        assert hashlib.sha1(f'blob {len(data)}\0'.encode()+data).hexdigest()==link['sha']
        if not file.exists():file.write_bytes(data)
    checks={}
    with tarfile.open(RAW/'data.tar.bz2',mode='r:bz2') as z:
        for i in z:
            if not (i.isfile() and re.fullmatch(r'data/(?:train|dev|test)(?:\.tables)?\.jsonl',i.name)):continue
            assert i.size<350_000_000 and i.name not in checks
            target=RAW/Path(i.name).name
            payload=z.extractfile(i).read()
            if target.exists():assert target.read_bytes()==payload
            else:
                with target.open('xb') as f:f.write(payload)
            checks[i.name]=dict(sha=sha(target),lines=payload.count(b'\n'),bytes=i.size)
            print(i.name,checks[i.name]['lines'],flush=True)
    assert len(checks)==6
    pin=dict(repo=root,source=sha(RAW/'data.tar.bz2'),files=checks)
    if (D/'source.json').exists():assert load(D/'source.json')==pin
    else:(D/'source.json').write_text(json.dumps(pin,indent=2))
if __name__=='__main__':acquire()
