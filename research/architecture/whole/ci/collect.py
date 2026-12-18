"""Download selected published CSV data only. Keep the local copy byte-exact and pinned."""
from source import *
import shutil

def wanted(item):
    p=item.filename.split('/')
    if p[0]!='rtp-torrent':return False
    if len(p)==2:return p[-1] in ('readme.md','tr_all_built_commits.csv')
    if '@' not in p[1]:return False
    if len(p)==3:return p[-1] in (p[1]+'.csv',p[1]+'-patches.csv')
    return len(p)==4 and p[2]=='baseline' and p[3].endswith('@untreated.csv')

def obtain():
    s,z=catalog()
    entries=sorted([f for f in z.infolist() if wanted(f)],key=lambda a:a.header_offset)
    assert len(entries)==62
    out=RAW/'records'
    out.mkdir(exist_ok=True)
    stats={}
    # Consolidate neighboring members. Avoid downloading repository contents or derived oracle rankings.
    spans=[]
    for f in entries:
        a=f.header_offset
        b=min(SIZE,a+f.compress_size+1024)
        if spans and a-spans[-1][1]<500000:spans[-1]=(spans[-1][0],b)
        else:spans.append((a,b))
    print('spans',len(spans),sum(b-a for a,b in spans),flush=True)
    for a,b in spans:
        s.prefetch(a,b)
        for f in entries:
            if not a<=f.header_offset<b:continue
            local=out/Path(f.filename).name
            assert local.resolve().is_relative_to(out.resolve()) and local.name not in stats
            part=local.with_suffix('.partial')
            with z.open(f) as src,part.open('wb') as dest:shutil.copyfileobj(src,dest,length=1<<18)
            assert part.stat().st_size==f.file_size
            if local.exists():
                assert sha(local)==sha(part)
                part.unlink()
            else:part.replace(local)
            stats[local.name]=dict(archive=f.filename,size=f.file_size,crc=f.CRC,sha256=sha(local))
            print(local.name,f.file_size,flush=True)
    assert len(stats)==62
    result=dict(source=URL,size=SIZE,files=stats)
    lock=D/'source.json'
    if lock.exists():assert result==json.loads(lock.read_text())
    else:lock.write_text(json.dumps(result,indent=2))

if __name__=='__main__':obtain()
