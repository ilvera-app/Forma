"""Candidate consequences on current observations. No SQL supervision or known answers."""
from records import *
from witness import typed,Unsupported
from functools import lru_cache
import statistics
def location(key):return RAW/(key+'-exposure')
def pins(key):
    return dict(feature=sha(D/'exposure.py'),domain=sha(D/'witness.py'),manifest=sha(path_for(key)/'manifest.json'),
                tables=load(D/'partition.json')[key]['hashes'][key+'-relations.json'])
@lru_cache(maxsize=90000)
def safe(ty,x):
    try:return typed(ty,x)
    except Unsupported:return None

def measure(t):
    fields=[];columns=[]
    for typ,group in zip(t['types'],zip(*t['rows']),strict=True):
        values=[safe(typ,v)for v in group]
        n=len(group)
        bad=values.count(None)
        freq=Counter(values)
        txt=[str(v)for v in group]
        raw=np.array([len(v)for v in txt])
        nums=[v for v in values if isinstance(v,float)]
        other=[math.log1p(abs(v)) for v in nums]or [0.]
        record=[float(bad>0),bad/n,math.log1p(n),math.log1p(len(freq)),len(freq)/n,
                sum(v==1 for v in freq.values())/n,max(freq.values())/n,
                math.log1p(float(raw.mean())),math.log1p(float(raw.std())),
                sum(w.isalpha()for w in txt)/n,sum(w.isnumeric()for w in txt)/n,
                sum(' 'in w for w in txt)/n,sum(w.isupper()for w in txt)/n,
                sum(w.istitle()for w in txt)/n,
                sum(v==0 for v in nums)/n,sum(v<0 for v in nums)/n,sum(v.is_integer()for v in nums)/n,
                sum(min(40.,z) for z in other)/len(other),min(40.,min(other)),min(40.,max(other))]
        columns.append(values)
        fields.append(record)
    return fields,columns

def view(t,columns,slots,bank):
    # Each cell proposes =, > or < on its own field. 3 means unavailable, including impossible text comparisons.
    v=len(bank);n=len(t['rows'])
    codes=np.empty((n,v),dtype=np.uint8)
    for i,((c,_,_),z) in enumerate(zip(slots,bank,strict=True)):
        j=int(c);ty=t['types'][j];item=safe(ty,z)
        if item is None:codes[:,i]=3
        elif ty=='text':codes[:,i]=[0 if val==item else 3 for val in columns[j]]
        else:codes[:,i]=[3 if val is None else 0 if val==item else 1 if val>item else 2 for val in columns[j]]
    unique,multiplicity=np.unique(codes,axis=0,return_counts=True)
    total=(np.eye(4,dtype='f')[unique]*multiplicity[:,None,None]).sum(0)
    fraction=total/n
    extra=np.concatenate([fraction,np.log1p(total[:,:3]),(total[:,:3]==0).astype('f'),(total[:,:3]==1).astype('f')],1)
    return unique,multiplicity,extra

def make(key):
    folder=location(key)
    folder.mkdir(exist_ok=True)
    if (folder/'built.json').exists():
        assert load(folder/'built.json')['source']==pins(key)
        return
    d=Data(key)
    q,tables=unlabelled(key)
    t0=time.perf_counter()
    info={};length=[]
    raw={'field':('f',20),'literal':('f',13),'code':('B',1),'count':('i',1)}
    streams={f:(folder/(f+'.partial')).open('wb')for f in raw}
    cached={}
    try:
        for i,r in enumerate(q):
            a=r['table'];t=tables[a]
            if a not in cached:cached[a]=measure(t)
            fields,columns=cached[a]
            codes,counts,b=view(t,columns,d.rows('ptr',i),d.bank[i])
            assert counts.sum()==len(t['rows'])
            length.append(len(codes))
            if i%5000==0:print(key,i,len(codes),round(time.perf_counter()-t0,1),flush=True)
            for k,arr in [('field',fields),('literal',b),('count',counts),('code',codes)]:
                s,w=raw[k]
                mat=np.asarray(arr,dtype=s)
                assert np.isfinite(mat).all()
                if w>1:assert mat.shape[1]==w
                streams[k].write(mat.tobytes())
    finally:
        for f in streams.values():f.close()
    for k in raw:
        a=folder/(k+'.partial');b=folder/(k+'.bin')
        if b.exists():
            assert sha(a)==sha(b)
            a.unlink()
        else:a.replace(b)
        info[b.name]=sha(b)
    put(folder/'n.json',length)
    info['n.json']=sha(folder/'n.json')
    put(folder/'built.json',dict(source=pins(key),hashes=info,format={k:list(v)for k,v in raw.items()}))
    print(key,'patterns',sum(length),max(length),'seconds',round(time.perf_counter()-t0,1),flush=True)

class Exposure:
    def __init__(self,d):
        self.d=d
        folder=location(d.split);m=load(folder/'built.json')
        assert m['source']==pins(d.split)
        for k,v in m['hashes'].items():assert sha(folder/k)==v
        self.n=np.array(load(folder/'n.json'),int)
        self.at=np.r_[0,np.cumsum(self.n)]
        self.start=np.r_[0,np.cumsum(self.n*d.widths['v'])]
        self.buffers={}
        for k,(s,w)in m['format'].items():
            f=np.memmap(folder/(k+'.bin'),dtype=s,mode='r')
            self.buffers[k]=f if w==1 else f.reshape(-1,w)
    def view(self,ids,b):
        for slot,k in [('field','c'),('literal','v')]:
            mask=b[k+'mask']
            j=np.where(mask,self.d.splits[k][ids,None]+np.arange(mask.shape[1]),0)
            b[slot]=self.buffers[slot][j]
            b[slot][~mask]=0.
        row_count=self.n[ids]
        y=np.arange(row_count.max())[None,:]
        ok=y<row_count[:,None]
        j=np.where(ok,self.at[ids,None]+y,0)
        b['multiplicity']=self.buffers['count'][j].astype('f')
        b['multiplicity'][~ok]=0.
        width=self.d.widths['v'][ids]
        which=np.arange(b['v'].shape[1])[None,None,:]
        positions=self.start[ids,None,None]+y[:,:,None]*width[:,None,None]+which
        mask=ok[:,:,None]&b['vmask'][:,None,:]
        codes=self.buffers['code'][np.where(mask,positions,0)]
        codes[~mask]=3
        b['cases']=codes
        return b

if __name__=='__main__':
    assert __debug__
    for split in sys.argv[1:]:
        assert split in ('train','dev','test')
        make(split)
