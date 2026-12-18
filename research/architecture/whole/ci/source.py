"""Read only selected members of the public RTPTorrent v1.1 archive. No checkout or execution."""
from pathlib import Path
import io,urllib.request,zipfile,sys,json,time,hashlib,os,re
from collections import Counter,defaultdict
D=Path(__file__).resolve().parent
RAW=D/'raw'
RAW.mkdir(exist_ok=True)
URL='https://zenodo.org/records/4046180/files/rtp-torrent-v11.zip?download=1'
SIZE=5016963482

def sha(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

def download(start,stop):
    dest=RAW/f'block_{start}_{stop}'
    if dest.exists() and dest.stat().st_size==stop-start:return dest
    assert 0<=start<stop<=SIZE
    for attempt in range(5):
        try:
            u=urllib.request.Request(URL,headers={'Range':f'bytes={start}-{stop-1}','Accept-Encoding':'identity'})
            with urllib.request.urlopen(u,timeout=80) as f:
                if f.status!=206 or f.headers['Content-Range']!=f'bytes {start}-{stop-1}/{SIZE}':
                    raise ValueError(f'wrong range {f.status}, {f.headers["Content-Range"]}')
                data=f.read(stop-start+1)
            if len(data)!=stop-start:raise ValueError('incomplete')
            tmp=dest.with_suffix('.partial')
            tmp.write_bytes(data)
            tmp.replace(dest)
            return dest
        except (OSError,ValueError) as e:
            if attempt==4:raise
            print('retry',e,flush=True)
            time.sleep(2**attempt)
    raise RuntimeError()

class Parts(io.RawIOBase):
    def __init__(self):
        self.pos=0
        self.limit=12<<20
        self.segments=[]
    def seekable(self):return True
    def tell(self):return self.pos
    def seek(self,offset,whence=0):
        self.pos=[0,self.pos,SIZE][whence]+offset
        assert 0<=self.pos<=SIZE
        return self.pos
    def prefetch(self,start,stop):
        while start<stop:
            end=min(start+self.limit,stop)
            f=download(start,end)
            self.segments.append((start,end,f))
            start=end
    def read(self,n=-1):
        stop=min(SIZE,self.pos+n) if n>=0 else SIZE
        out=[]
        while self.pos<stop:
            for a,b,path in reversed(self.segments):
                if a<=self.pos<b:
                    m=min(stop,b)-self.pos
                    with path.open('rb') as f:
                        f.seek(self.pos-a)
                        data=f.read(m)
                    if len(data)!=m:raise ValueError('short read')
                    out.append(data)
                    self.pos+=m
                    break
            else:
                start=max(0,self.pos-(65536 if self.pos>SIZE-65536 else 0))
                self.prefetch(start,min(SIZE,max(stop,self.pos+65536)))
        return b''.join(out)

def catalog():
    source=Parts()
    return source,zipfile.ZipFile(source)

def index():
    source,archive=catalog()
    stats=defaultdict(list)
    for entry in archive.infolist():
        parts=entry.filename.split('/')
        if len(parts)<4:print(entry.filename,entry.file_size) if len(parts)==2 or entry.file_size>0 else None
        else:stats['/'.join(parts[1:3])].append(entry)
    inventory={k:dict(n=len(g),size=sum(r.file_size for r in g),compressed=sum(r.compress_size for r in g),
                     first=min(r.header_offset for r in g),end=max(r.header_offset+r.compress_size+256 for r in g),
                     example=g[0].filename) for k,g in stats.items()}
    (RAW/'index.json').write_text(json.dumps(inventory,indent=2))
    print(len(inventory),list(inventory.items())[:9])

if __name__=='__main__':index()
