"""Infer conditional transformations from partially preserved state.
No hidden operators, task identifiers, example outputs or seeds are imported.
"""
from .relation_bank import subsets
import numpy as np

def matchings(allowed,limit):
    # Enumerate injective assignments, exposing forced variables first.
    if not allowed.any(0).all()or not allowed.any(1).all():return []
    k=len(allowed)
    bits=allowed@(1<<np.arange(k))
    out=[]
    match=np.zeros(k,int)
    def walk(left,used):
        if not left:
            out.append(match.copy())
            return
        i=min(left,key=lambda j:(int(bits[j])&~used).bit_count())
        choices=int(bits[i])&~used
        rest=left-{i}
        while choices and len(out)<limit:
            b=choices&-choices
            choices-=b
            match[i]=b.bit_length()-1
            walk(rest,used|b)
    walk(set(range(k)),0)
    return out

def partial_fit(x,y,c,limit=260):
    """Align the two subpopulations of each possible early event.
    A later event acts on both sides, so each output must have a common
    predecessor even when some responses were erased. Search recursively."""
    n,h=x.shape
    d=c.shape[1]
    code=(c>0)@(1<<np.arange(d))
    # Table rows are source channels. Columns are possible destinations.
    conflict=(x[:,:,None]*y[:,None,:])<0
    table=np.ones((1<<d,h,h),bool)
    for k in range(len(table)):
        table[k]=~conflict[code==k].any(0)
        if not matchings(table[k],1):return []
    found=[]
    budget=[limit]
    def visit(t,available,path):
        if budget[0]<=0 or len(found)>=16:return
        budget[0]-=1
        if not available:
            for dest in matchings(t[0].T,16-len(found)):
                found.append((path,dest))
            return
        candidates=[]
        for i,k in enumerate(available):
            take=np.arange(len(t))
            left=take[(take&(1<<i))==0]
            a,b=t[left],t[left+(1<<i)]
            compatible=np.all((a.astype(np.int16)@b.transpose(0,2,1))>0,axis=0)
            matches=matchings(compatible,128)
            if matches:candidates.append((len(matches),i,k,a,b,matches))
        for _,i,k,a,b,matches in sorted(candidates,key=lambda row:row[:2]):
            rest=available[:i]+available[i+1:]
            for p in matches:
                if budget[0]<=0 or len(found)>=16:return
                merged=a&b[:,p]
                if not merged.any(1).all()or not merged.any(2).all():continue
                if len(merged)>1 and not all(matchings(mat,1)for mat in merged):continue
                visit(merged,rest,path+[(k,p)])
    visit(table,tuple(range(d)),[])
    return found

def apply(a,b,path,final):
    x=a.copy()
    for i,p in path:
        active=b[:,i]>0
        x[active]=x[active][:,p]
    return x[:,final]

def lost_regions(labels):
    # Lossy compression preserves counts while mapping each equivalence
    # class to a representative. Search for ordered representatives.
    h=labels.shape[1]
    order=labels.sum(0).argsort()
    y=labels[:,order]
    nested=(y[:,:,None]<=y[:,None,:]).all(0)
    masks=np.arange(1,1<<h)
    selected=(masks[:,None]>>np.arange(h))&1
    bad=np.triu(~nested,1)
    valid=((selected@bad*selected).sum(1)==0)&(selected.sum(1)>=2)
    for idx in masks[valid][np.argsort(selected[valid].sum(1))]:
        yield order[selected[idx-1].astype(bool)]

def restore_group(learn,query):
    counts=learn.sum(1)
    values,index=np.unique(counts,return_index=True)
    records=learn[index]
    out=np.zeros_like(query,dtype=float)
    for j,total in enumerate(query.sum(1)):
        lo=records[values<=total][-1] if (values<=total).any() else -np.ones(query.shape[1])
        hi=records[values>=total][0] if (values>=total).any() else np.ones(query.shape[1])
        out[j]=lo
        uncertain=lo!=hi
        if uncertain.any():out[j,uncertain]=(total-lo[~uncertain].sum())/uncertain.sum()
    return out

def infer(x,z,q):
    h=z.shape[1]
    arrays=subsets(x.shape[1],h)
    ok=np.flatnonzero((x[:,arrays].sum(2)==z.sum(1,keepdims=True)).all(0))
    if len(ok)!=1:return None
    cols=arrays[ok[0]]
    keys=np.setdiff1d(np.arange(x.shape[1]),cols)
    a,b=x[:,cols],q[:,cols]
    c,t=x[:,keys],q[:,keys]
    proposals=[]
    best=h+1
    for j in range(len(keys)):
        for sign in (-1,1):
            active=c[:,j]==sign
            if min(active.sum(),(~active).sum())<6:continue
            rem=np.arange(len(keys))!=j
            for ids in lost_regions(z[active]):
                if len(ids)>best:break
                table=z[active][:,ids]
                unknown=active&(abs(z[:,ids].sum(1))<len(ids))
                if unknown.sum()<3:continue
                masked=z.copy()
                masked[np.ix_(unknown,ids)]=0
                hypotheses=partial_fit(a,masked,c[:,rem])
                if not hypotheses:continue
                for path,dest in hypotheses:
                    replay=apply(a,c[:,rem],path,dest)
                    if np.any((replay!=masked)&(masked!=0)):raise ValueError("invalid alignment")
                    idx=np.ix_(active,ids)
                    if not np.all(replay[idx].sum(1)==table.sum(1)):continue
                    if not np.array_equal(restore_group(table,replay[idx]),table):continue
                    new=apply(b,t[:,rem],path,dest).astype(float)
                    loc=np.ix_(t[:,j]==sign,ids)
                    new[loc]=restore_group(table,new[loc])
                    best=len(ids)
                    proposals.append((best,new))
    if not proposals:return None
    return np.mean([u for cost,u in proposals if cost==best],axis=0)
