"""Only anonymous integer inputs and a bounded ask callback enter this module."""
import numpy as np
from policy import Protocol,posterior,library
from functools import lru_cache
def atoms(x):
    out=[];cost=[];names=[]
    def add(a,p,s):
        out.append(a);cost.append(p);names.append(s)
    for i,z in enumerate(x.T):
        for c in (-16,-4,-1,0,1,2,4,16):
            add(z<c,1.3 if c in [0,1] else 3.6 if c in [-1,2] else 4.8,f'x{i}<{c}')
            add(z==c,0 if c==0 else 2.8 if c in [1,-1] else 4.6,f'x{i}={c}')
        for j,y in enumerate(x.T[:i]):
            add(z<y,2.1,f'x{i}<x{j}');add(y<z,2.1,f'x{j}<x{i}')
            add(z==y,1.4,f'x{i}=x{j}')
            add(z+y<0,4.7,f'x{i}+x{j}<0');add(z*y>0,4.7,f'x{i}*x{j}>0')
    h=np.array(out,bool);c=np.array(cost)
    return np.vstack([h,~h]),np.r_[c,c],names+['!('+s+')' for s in names]
def choose(h,c,y,n,unique=False):
    # All expressions also serve as their negations.
    err=np.sum(h!=y,axis=1)
    flip=err>len(y)/2
    loss=np.minimum(err,len(y)-err)*3.2+c
    ids=np.argsort(loss,kind='stable')
    if unique:
        _,idx=np.unique(np.packbits(h[ids]^flip[ids,None],axis=1),axis=0,return_index=True)
        ids=ids[np.sort(idx)]
    return ids[:n],flip,loss
class Engine:
    def __init__(self,x,test):
        self.x=x;self.test=test
        self.a,self.c,self.names=atoms(x);self.at=atoms(test)[0]
        self.base=Protocol(x);self.hold=library(test)
        self.n=len(self.a)//2
        self.block={}
    def constant(self,kind,stage):
        key=kind,stage
        if key in self.block:return self.block[key]
        rng=np.random.default_rng(998+stage)
        n=self.n;w=np.exp(-self.c*.65);w/=sum(w)
        large=kind.startswith('big')
        if kind in ('fixed','bigfixed'):
            # Highest-prior signed conjunctions. The same candidate set is used on every task.
            l,r=np.triu_indices(2*n,1)
            valid=l%n!=r%n;l,r=l[valid],r[valid]
            order=np.argsort(self.c[l]+self.c[r],kind='stable')[:(16384 if large else 2048)]
            p=np.stack([l[order],r[order]],1)
            ids=np.argsort(self.c,kind='stable')[:(64 if large else 32)]
            extra=[]
            for depth in (3,4):
                size=768 if large else 128
                src=p[:size] if depth==3 else extra[-1][:size]
                comb=np.c_[np.repeat(src,len(ids),axis=0),np.tile(ids,len(src))]
                comb=np.sort(comb,axis=1)
                comb=np.unique(comb[np.all(np.diff(np.sort(comb%n,axis=1),axis=1)!=0,axis=1)],axis=0)
                extra.append(comb[np.argsort(self.c[comb].sum(1),kind='stable')[:(20480 if large else 1024)]])
            pieces=[p]+extra
        else:
            pieces=[rng.choice(2*n,size=(count*(13 if large else 1),depth),p=w) for depth,count in [(2,2048),(3,1024),(4,1024)]]
        chunks=[]
        for ix in pieces:
            h=self.a[ix[:,0]].copy()
            mask=np.zeros(len(ix),int)
            for k in range(1,ix.shape[1]):
                if k>1:
                    flip=rng.integers(2,size=len(ix)).astype(bool) if kind in ('blind','bigblind') else np.arange(len(ix))%2==0
                    h^=flip[:,None];mask|=flip.astype(int)<<k
                h&=self.a[ix[:,k]]
            cost=self.c[ix].sum(1)+(ix.shape[1]-1)*2.6
            chunks.append((h,cost,ix,mask))
        self.block[key]=chunks
        return chunks
    def search(self,kind,idx,y,stage):
        a,c=self.a,self.c;n=self.n
        blocks=[(a[:n],c[:n],None)]
        if kind in ('guided','fuse'):
            parent=a[:n];pc=c[:n]
            for depth,(width,breadth) in enumerate([(16,64),(8,64),(8,64)]):
                ids,flip,loss=choose(parent[:,idx],pc,y,width,True)
                # Pair both polarities of promising partial rules with candidate corrections.
                left=np.repeat(ids,2);neg=np.tile([False,True],len(ids))
                vals=parent[left][:,idx]^neg[:,None]
                # For L AND R, labels where L is false are invariant. Use signed
                # residual correlations where L is true to rank the R choices.
                gain=(vals.astype('f')*(2*y.astype('f')-1))@a[:,idx].astype('f').T
                rank=3.2*np.abs(gain-vals@(y.astype(float)-.5)[:,None])-.7*c
                right=np.argsort(-rank,axis=1,kind='stable')[:,:breadth].reshape(-1)
                left=np.repeat(left,breadth);neg=np.repeat(neg,breadth)
                h=(parent[left]^neg[:,None])&a[right]
                pc=pc[left]+c[right]+2.6
                blocks.append((h,pc,(left,neg,right)));parent=h
        else:
            for h,cost,ix,mask in self.constant(kind,stage if kind in ('blind','bigblind') else 0):
                blocks.append((h,cost,(ix,mask)))
        if kind=='fuse':
            # Learn a 4-bit truth table from evidence for each pair of retained units.
            # Ignore underdetermined completions by using majority and false for ties.
            # Only keep dependencies that actually use both inputs.
            parents=[];positions=[];costs=[]
            for depth,(h,cost,_) in enumerate(blocks[0:3]):
                keep,_,_=choose(h[:,idx],cost,y,32,True)
                parents.extend(h[keep]);costs.extend(cost[keep]);positions.extend((depth,k) for k in keep)
            P=np.array(parents);l,r=np.triu_indices(len(P),1)
            codes=P[l][:,idx]*2+P[r][:,idx].astype('i1')
            margins=np.stack([((codes==k)@(2*y.astype('i4')-1)) for k in range(4)],1)
            table=(margins>0)
            valid=((table[:,:2]!=table[:,2:]).any(1)&(table[:,::2]!=table[:,1::2]).any(1))
            table=table[valid];l=l[valid];r=r[valid]
            signed=table[np.arange(len(l))[:,None],P[l]*2+P[r].astype('i1')]
            weights=np.array(costs)
            penalty=weights[l]+weights[r]+2.6+(table.sum(1)==2)*1.5
            blocks.append((signed,penalty,('fuse',l,r,table,positions)))
        H=np.vstack([b[0] for b in blocks]);C=np.concatenate([b[1] for b in blocks])
        err=(H[:,idx]!=y).sum(1)
        flip=err>len(idx)/2
        loss=3.2*np.minimum(err,len(idx)-err)+C
        # Keep distinct probe predictions. No score input used in selection.
        order=np.argsort(loss,kind='stable')[:768]
        _,pos=np.unique(np.packbits(H[order]^flip[order,None],axis=1),axis=0,return_index=True)
        keep=order[np.sort(pos)[:96]]
        weights=np.exp(loss[keep[0]]-loss[keep]);weights/=weights.sum()
        bounds=np.cumsum([len(b[0]) for b in blocks])
        def build(k,i):
            if k==0:return self.at[i],self.names[i]
            if kind=='fuse' and k==4:
                _,l,r,table,pos=blocks[k][2]
                u,s=build(*pos[l[i]]);v,t=build(*pos[r[i]])
                return table[i][u*2+v.astype('i1')],'op'+''.join(str(int(b)) for b in table[i])+'('+s+','+t+')'
            if kind in ('guided','fuse'):
                l,f,r=blocks[k][2];v,s=build(k-1,l[i])
                if f[i]:v=~v;s='!('+s+')'
                return v&self.at[r[i]],'('+s+' AND '+self.names[r[i]]+')'
            ix,mask=blocks[k][2];v=self.at[ix[i,0]];s=self.names[ix[i,0]]
            for j,u in enumerate(ix[i,1:],1):
                if mask[i]&(1<<j):v=~v;s='!('+s+')'
                v=v&self.at[u];s='('+s+' AND '+self.names[u]+')'
            return v,s
        def readout():
            out=[];best=''
            for j in keep:
                k=np.searchsorted(bounds,j,side='right')
                v,s=build(k,j-(bounds[k-1] if k else 0))
                if flip[j]:v=~v;s='!('+s+')'
                if not best:best=s
                out.append(v)
            return weights@np.array(out,float),best
        return (H[keep]^flip[keep,None]).astype(float),weights,readout,(len(H)-n if kind!='fuse' else len(H)-n-len(table)+len(P)*(len(P)-1)//2)
    def run(self,kind,ask):
        if kind=='old':
            seq=self.base.select('uncertain',ask)
            return seq,{n:(posterior(self.base.h,seq[:n])@self.hold,'') for n in (16,32)},0
        # Start from the same first eight queries as the previous disagreement policy.
        seq=[];h=self.base.h;w=np.full(len(h),1/len(h),dtype='f')
        out={};count=0
        for step in range(33):
            if step and step%8==0:
                idx,y=np.array(seq).T
                h,w,read,cost=self.search(kind,idx,y,step//8)
                count+=cost
                if step in (16,32):out[step]=read()
            if step==32:break
            if step<2:k=step
            else:
                p=w@h;score=p*(1-p);score[[j for j,_ in seq]]=-1;k=int(score.argmax())
            y=int(ask(k));seq.append((k,y))
            w*=np.where(h[:,k]==y,.94,.06).astype(w.dtype);w/=w.sum()
        return seq,out,count

