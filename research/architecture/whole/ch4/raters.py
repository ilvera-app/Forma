"""Read the two website responses, website label and a within-study index. Drop demographics."""
from supply import *
from collections import Counter
import csv,io,subprocess
import numpy as np
D=CACHE/'calista'
def fetch():
    x,=[it for it in load(D/'tree.json') if it['path'].endswith('.rar')]
    r=verified(D,'study.rar','https://raw.githubusercontent.com/'+DATA+'/'+COMMIT+'/'+x['path'],x['size'],x['sha'])
    put(D/'source-ratings.json',r)

def unpack():
    fetch()
    p=subprocess.Popen([r'C:\Program Files\7-Zip\7z.exe','e','-so',str(D/'study.rar'),'ae_only_unambiguous_1000.csv'],stdout=subprocess.PIPE)
    parsed=csv.reader(io.TextIOWrapper(p.stdout,encoding='latin-1'))
    cols=next(parsed)
    a,b,c,d=[cols.index(k) for k in ('website','participant_id','response.x','response.y')]
    index={}
    pages={}
    out=[]
    try:
        for record in parsed:
            web=record[a]
            m=re.fullmatch(r'(english|foreign|webby)_(\d+)',web)
            assert m and record[b]
            page=m[1]+'/'+str(int(m[2]))+'.png'
            site=pages.setdefault(page,len(pages))
            session=index.setdefault(record[b],len(index))
            x,y=[int(record[k]) for k in (c,d)]
            assert 0<=x<=9 and 0<=y<=9
            out.append((session,site,x,y))
    finally:
        p.stdout.close()
        rc=p.wait()
    assert rc==0
    z=np.array(out,np.int32)
    cnt=np.bincount(z[:,0])
    dupe=len(z)-len(np.unique(z[:,0]*len(pages)+z[:,1]))
    missing=[k for k in pages if not (D/k).is_file()]
    print(len(z),len(index),len(pages),'missing files',len(missing),missing[:5],'duplicate',dupe,'length',np.quantile(cnt,[0,.05,.5,.95,1]),flush=True)
    metadata=dict(rows=len(z),raters=len(index),sites=len(pages),missing=missing,duplicate=dupe,invalid=int((z[:,2:]==0).any(1).sum()),percentiles=np.quantile(cnt,[0,.05,.5,.95,1]).tolist(),code=sha(ROOT/'raters.py'),archive=sha(D/'study.rar'))
    dest=CACHE/'responses.npz'
    if not dest.exists():np.savez(dest,values=z,web=list(pages))
    else:
        copy=np.load(dest)
        assert np.array_equal(copy['values'],z) and list(copy['web'])==list(pages)
    put(ROOT/'responses.json',dict(**metadata,hash=sha(dest)))
if __name__=='__main__':
    assert __debug__
    unpack()
