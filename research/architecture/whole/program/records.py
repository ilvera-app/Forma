"""Ragged observation tensors with a separate scoring path."""
import os
for k in ('MKL_NUM_THREADS','OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[k]='1'
from ground import D,RAW,load,put,sha,FIELDS,inputs,np,Counter,json,time,sys,hashlib,path_for
import math
OPS=('project','max','min','count','sum','average')
COMPARE=('equal','above','below')

def signature(program):
    return int(program['sel']),int(program['agg']),frozenset((int(col),int(op),str(val).lower())for col,op,val in program['conds'])

def value_key(value):return str(value).lower()

def unlabelled(split):
    pin=load(D/'partition.json')[split]['hashes']
    for kind in ['public','relations']:
        file=split+'-'+kind+'.json'
        assert sha(RAW/file)==pin[file]
    return (load(RAW/(split+'-'+kind+'.json')) for kind in ['public','relations'])

class Data:
    def __init__(self,split):
        self.split=split
        folder=path_for(split)
        m=load(folder/'manifest.json')
        assert m['method']==sha(D/'ground.py') and m['vocabulary']==sha(RAW/'vocab.json')
        assert m['sizes']==sha(folder/'sizes.json') and m['values']==sha(folder/'values.json')
        self.size=np.array(load(folder/'sizes.json'),dtype='i')
        self.bank=load(folder/'values.json')
        self.n=len(self.size)
        assert self.n==len(self.bank)==m['cases']
        self.widths={k:self.size[:,j]for j,k in enumerate(FIELDS)}
        self.splits={k:np.r_[0,np.cumsum(a)] for k,a in self.widths.items()}
        self.raw={}
        for k,(w,t) in FIELDS.items():
            f=folder/(k+'.bin')
            assert sha(f)==m['views'][k]
            self.raw[k]=np.memmap(f,mode='r',dtype=t).reshape(-1,w)
            assert len(self.raw[k])==self.splits[k][-1]
        assert np.all(self.widths['c']*self.widths['q']==self.widths['edge'])
        self.raw['hlen']=self.raw['hlen'].ravel()
        hi=np.r_[0,np.cumsum(self.raw['hlen'])]
        assert len(self.raw['hid'])==hi[-1]
        self.hi=hi
    def rows(self,k,i):return self.raw[k][self.splits[k][i]:self.splits[k][i+1]]
    def batches(self,ids=None,seed=None,size=128):
        order=np.arange(self.n) if ids is None else np.asarray(ids)
        if seed!=None:
            rng=np.random.default_rng(seed)
            order=rng.permutation(order)
        q,c,v=(self.widths[k][order]for k in ('q','c','v'))
        # Bucketing changes only the padding cost. The model never reads an absolute example ID.
        ordering=np.lexsort((v,c,q//5,np.minimum(v//8,3),c//4))
        order=order[ordering]
        groups=[order[j:j+size] for j in range(0,len(order),size)]
        if seed!=None:rng.shuffle(groups)
        yield from groups
    def batch(self,ids):
        b=len(ids)
        out={}
        ranges={}
        for k in ('q','c','v'):
            width=self.widths[k][ids]
            length=max(1,int(width.max()))
            ok=np.arange(length)<width[:,None]
            offsets=np.where(ok,self.splits[k][ids,None]+np.arange(length),0)
            out[k+'mask']=ok
            out[k]=self.raw[k][offsets]
            ranges[k]=offsets
        out['qid']=self.raw['qid'][ranges['q']]
        out['ptr']=self.raw['ptr'][ranges['v']].copy()
        out['ptr'][~out['vmask']]=0
        cw=self.widths['c'][ids]
        qw=self.widths['q'][ids]
        columns=np.arange(out['cmask'].shape[1])
        words=np.arange(out['qmask'].shape[1])
        index=self.splits['edge'][ids,None,None]+columns[None,:,None]*qw[:,None,None]+words
        mask=out['cmask'][:,:,None]&out['qmask'][:,None,:]
        out['edge']=self.raw['edge'][np.where(mask,index,0)]
        out['edge'][~mask]=0.
        hs=np.where(out['cmask'],self.raw['hlen'][ranges['c']],0)
        wh=np.arange(hs.max())
        links=self.hi[ranges['c']][...,None]+wh
        out['hmask']=hs[...,None]>wh
        out['hid']=self.raw['hid'][np.where(out['hmask'],links,0)]
        for k,m in [('q','qmask'),('qid','qmask'),('c','cmask'),('v','vmask'),('hid','hmask')]:
            out[k][~out[m]]=0
        return out
    def program(self,j,target,conditions):
        # Conditions are offered binding indices paired with a relation, not ground-truth positions.
        s,a=divmod(int(target),6)
        slots=self.rows('ptr',j)
        clauses=[[int(slots[i,0]),int(k),self.bank[j][i]] for i,k in conditions]
        return dict(sel=s,agg=a,conds=sorted(clauses))

def grades(split):
    file=split+'-gold.json'
    assert sha(RAW/file)==load(D/'partition.json')[split]['hashes'][file]
    return load(RAW/file)

def labeled(data):
    if data.split not in ('train','dev'):raise ValueError('prohibited use of evaluation answers')
    targets=grades(data.split)
    y=np.zeros((data.n,6),dtype=np.int64)
    y[:,2:]=-1
    counts=Counter()
    for j,r in enumerate(targets):
        sel,agg,conditions=signature(r['target'])
        bank=data.bank[j]
        slots=data.rows('ptr',j)
        numeric=data.rows('c',j)[:,0]
        if len(conditions)>4 or sel in {c[0]for c in conditions} or len({c[0]for c in conditions})!=len(conditions):
            counts['shape']+=1;y[j,0]=-1;continue
        if not numeric[sel] and agg not in (0,3):
            counts['typing']+=1;y[j,0]=-1;continue
        y[j,:2]=[sel*6+agg,len(conditions)]
        for k,(col,op,val) in enumerate(sorted(conditions)):
            picks=[i for i,v in enumerate(bank) if slots[i,0]==col and value_key(v)==val]
            if len(picks)!=1 or op and not numeric[col]:
                counts['missing']+=1;y[j,0]=-1;break
            y[j,2+k]=int(picks[0]*3+op)
    print(data.split,'target diagnostics',dict(counts),flush=True)
    return y

def naive(d):
    total=[]
    for j in range(d.n):
        columns=d.rows('c',j)
        cells=d.rows('v',j)
        links=d.rows('ptr',j)
        selected={}
        # Prefer long, exact, unambiguous spans, ignoring punctuation and substring fragments.
        used=set()
        for i in sorted(range(len(cells)),key=lambda i:(-cells[i,0],-cells[i,8],i)):
            c,start,stop=links[i]
            w=set(range(start,stop+1))
            if cells[i,1]<1 or cells[i,6] or cells[i,0]<1 or c in selected or used&w:continue
            if len(selected)>=min(4,len(columns)-1):break
            selected[c]=(i,0)
            used|=w
        sel=max((k for k in range(len(columns)) if k not in selected),key=lambda k:(columns[k,6],columns[k,5],columns[k,4]))
        total.append(d.program(j,6*sel,selected.values()))
    return total

if __name__=='__main__':
    for name in ['train','dev']:
        d=Data(name)
        y=labeled(d)
        print(d.n, int((y[:,0]<0).sum()))
        for ids in d.batches():
            b=d.batch(ids)
            assert (b['qmask'].sum(1)==d.widths['q'][ids]).all()
            assert np.all(b['ptr'][:,:,0]<np.expand_dims(d.widths['c'][ids],1))
            assert np.all(b['ptr'][:,:,2]<np.expand_dims(d.widths['q'][ids],1))
        if name=='dev':
            sample=naive(d)
            gold=grades('dev')
            print('simple',sum(signature(u)==signature(t['target']) for u,t in zip(sample,gold,strict=True)))
