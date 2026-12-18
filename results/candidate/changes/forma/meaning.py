"""Match an anonymous behavior to measured experience. No knowledge of task names."""
from __future__ import annotations

from collections import Counter,defaultdict
from dataclasses import dataclass
from functools import lru_cache
import itertools,math
import numpy as np

from .concepts import INT,REAL,TEXT,BOOL,ITEMS,Term,kind,shape,same
from .imagine import summary,relation
from .paths import sha,key,read,require,MODELS

TAG={INT:"i",BOOL:"b",TEXT:"t",ITEMS:"q",REAL:"r"}


def signature(column):
    k=shape(column)
    if k!=ITEMS:return TAG.get(k,"?")
    elements={type(v)for a in column for v in a}
    if not elements:return "e"
    if elements=={str}:return "w"
    if elements=={bool}:return "p"
    if elements=={float}:return "n"
    if elements=={int}:return "q"
    return "?"


def metrics(seq):
    """Measure content without storing an alphabet, project or word identity."""
    text=[]
    numbers=[]
    total=0
    for v in seq:
        if type(v)is list:
            total+=len(v)
            text.extend(s for s in v if type(s)is str)
            numbers.extend(s for s in v if type(s)in (float,int))
        elif type(v)is str:text.append(v)
        elif type(v)in (float,int):numbers.append(v)
    chars="".join(text)
    count=max(1,len(chars))
    values=np.asarray(numbers or [0.],dtype="d")
    return [*summary(seq),len(set(chars))/count,sum(map(str.islower,chars))/count,
           sum(map(str.isupper,chars))/count,sum(map(str.isspace,chars))/count,
           sum(map(str.isdigit,chars))/count,sum(map(str.isalnum,chars))/count,
           float(np.mean(values<0)),float(np.mean(values==0)),float(np.mean(values>0)),
           math.log1p(total/len(seq))]


def association(a,b):
    num=0
    x=[]
    y=[]
    extra=np.zeros(12)
    for u,v in zip(a,b,strict=True):
        if type(u)in (list,str)and type(u)is type(v):
            l,k=len(u),len(v)
            inter=sum((Counter(u)&Counter(v)).values())
            n=max(1,l,k)
            extra+=[inter/max(1,l),inter/max(1,k),l<=k,l>=k,same(u[-k:],v),same(u[::-1],v),
                    l-k==1,k-l==1,abs(l-k)/n,abs(l-k)<=1,l==2*k,k==2*l]
        if type(u)in (int,float,list,str)and type(v)in (int,float,list,str):
            x.append(float(len(u)if type(u)in (list,str)else u))
            y.append(float(len(v)if type(v)in (list,str)else v))
            num+=1
    stats=[0.]*5
    if num:
        mu=sum(x)/num
        mv=sum(y)/num
        u=sum((min(1e80,max(-1e80,v-mu)))**2 for v in x)
        v=sum((min(1e80,max(-1e80,w-mv)))**2 for w in y)
        if math.isfinite(mu)and math.isfinite(mv):
            cov=sum(min(1e80,max(-1e80,z-mu))*min(1e80,max(-1e80,w-mv)) for z,w in zip(x,y))
            stats=[sum(z==w for z,w in zip(x,y))/num,sum(abs(z-w)==1 for z,w in zip(x,y))/num,
                 cov/max(math.sqrt(u)*math.sqrt(v),1e-14),math.tanh(cov/max(u,1e-14)),
                 (abs(mu)-abs(mv))/(1+abs(mu)+abs(mv))if math.isfinite(abs(mu)+abs(mv))else 0.]
    return [*relation(a,b),*list(extra/len(a)),*stats]


def describe(columns,target):
    desc=metrics(target)
    for c in columns:
        desc.extend(metrics(c))
        desc.extend(association(c,target))
    for a,b in itertools.combinations(columns,2):desc.extend(association(a,b))
    return np.nan_to_num(np.clip(np.asarray(desc,dtype="d"),-50.,50.)).astype("f")


def projector(features,ids):
    """Diagonal metric learned from synthetic repetitions, within vs between variation."""
    rows=np.asarray(features,dtype="d")
    mu=rows.mean(0)
    variation=rows.var(0)
    classes,labels=np.unique(ids,return_inverse=True)
    total=np.zeros((len(classes),rows.shape[1]))
    np.add.at(total,labels,rows)
    center=total/np.bincount(labels)[:,None]
    within=(rows-center[labels]).var(0)
    ratio=np.maximum(0,(variation-within)/(variation+.012))
    scale=np.sqrt((.05+ratio)/(variation+.055))
    return mu.astype("f"),scale.astype("f")


class Index:
    """Several sample sizes form a small cloud for each role binding and effect."""
    def __init__(self,path):
        meta=read(path.with_suffix(".json"))
        self.id=sha(path)
        require(self.id==meta["weights"],"Effect predictor changed")
        self.terms=[Term.read(a["code"])for a in meta["forms"]]
        self.support=np.asarray([a["support"]for a in meta["forms"]],"i")
        self.size=np.asarray([t.size for t in self.terms],"f")
        self.prior=np.log1p(self.support)-.55*np.log(self.size)
        self.n={i:np.asarray([j for j,t in enumerate(self.terms)if len(t.uses)==i],"i")for i in range(1,4)}
        self.by_input=defaultdict(list)
        self.by_type={}
        self.params={}
        with np.load(path,allow_pickle=False)as f:
            tags=sorted(k.split("_")[0]for k in f.files if k.endswith("_idx"))
            for k in tags:
                labels=f[k+"_idx"]
                self.by_type[k]=labels
                self.by_input[k[:-1]].append(k)
                self.params[k]=f[k+"_mu"],f[k+"_scale"],f[k+"_anchors"]

    def compare(self,tag,columns,target,mode="effects"):
        idx=self.by_type.get(tag)
        if idx is None:return [],[]
        if mode=="types":return idx,self.prior[idx]
        mu,scale,anchors=self.params[tag]
        v=np.clip((describe(columns,target)-mu)*scale,-6.,6.)
        d=anchors-v
        distance=np.einsum("nkf,nkf->nk",d,d)
        loss=.85*distance.min(1)+.15*distance.mean(1)
        return idx,.24*self.prior[idx]-loss/max(.3,np.sqrt(anchors.shape[2])*.34)

    def options(self,columns,target,mode="effects",cap=2048,complete=False,max_roles=3):
        kinds="".join(map(signature,columns))
        y=signature(target)
        if "?"in kinds+y or not columns:return []
        rng=np.random.default_rng(int(key([columns,target])[:12],16))
        offers=[]
        for arity in range(1,min(max_roles,len(columns))+1):
            if complete and arity!=len(columns):continue
            for order in itertools.islice(itertools.permutations(range(len(columns)),arity),36):
                tags="".join(kinds[i]for i in order)+y
                group=tuple(columns[i]for i in order)
                if mode in ("random","frequency"):
                    idx=self.n[arity]
                    score=rng.random(len(idx))if mode=="random"else self.prior[idx]
                else:
                    if "e"in tags:continue
                    idx,score=self.compare(tags,group,target,mode)
                if not len(idx):continue
                if len(idx)>cap:
                    use=np.argpartition(-score,cap-1)[:cap]
                    idx,score=idx[use],score[use]
                bonus=.65*arity/max(1,len(columns)) if mode!="random"else 0.
                offers.extend((float(v)+bonus,int(i),order)for i,v in zip(idx,score))
        offers.sort(key=lambda t:(-t[0],t[1],t[2]))
        return offers[:cap]

    def inputs(self,columns,arity=None,*,cap=256):
        """Useful intermediate effects for which no desired answer is known yet."""
        glyphs="".join(map(signature,columns))
        offers=[]
        for n in range(1,min(3,len(columns))+1):
            if arity and n!=arity:continue
            for order in itertools.islice(itertools.permutations(range(len(columns)),n),36):
                tag="".join(glyphs[j]for j in order)
                for k in self.by_input.get(tag,()):
                    ids=self.by_type[k]
                    offers.extend((float(self.prior[i]),int(i),order)for i in ids)
        return sorted(offers,key=lambda q:(-q[0],q[1],q[2]))[:cap]


@lru_cache(maxsize=3)
def index(path=None):
    return Index(path or MODELS/"effects.npz")

