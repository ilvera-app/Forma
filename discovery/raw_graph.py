"""Learn a representation from the observation table as a bipartite graph.

No fixed statistics of pairs or triples. The two observed symbols are edge types.
A row starts with its observed outcome and a column with its query symbol.
Each recurrent pass learns what information to send, store, route and read.
"""
from __future__ import annotations
import torch
from torch import nn
from .adaptive_basis import AdaptiveBasis


class Send(nn.Module):
    def __init__(self,width):
        super().__init__()
        self.message=nn.Linear(width,2*width)
        self.write=nn.Sequential(nn.Linear(width*2,width*2),nn.SiLU(),nn.Linear(width*2,width))

    def forward(self,edges,src,dst):
        a,b=self.message(src).chunk(2,-1)
        # A dense product implements sum pooling over both types of edges.
        # Toggling every edge and exchanging the two maps leaves delivery unchanged.
        received=(edges @ (b-a) + a.sum(1,keepdim=True)) * (src.size(1)**-.5)
        return dst + self.write(torch.cat([dst,received],-1)).tanh()


class Exchange(nn.Module):
    def __init__(self,w):
        super().__init__()
        self.to_column=Send(w)
        self.to_row=Send(w)
        self.pool=nn.Linear(w,2*w)
        self.readout=nn.Sequential(nn.Linear(2*w,2*w),nn.SiLU(),nn.Linear(2*w,1))

    def read(self,t):
        attention,value=self.pool(t).chunk(2,-1)
        return (attention.softmax(1)*value).sum(1)

    def forward(self,edges,rows,cols):
        cols=self.to_column(edges.mT,rows,cols)
        rows=self.to_row(edges,cols,rows)
        code=torch.cat([self.read(rows),self.read(cols)],1)
        return rows,cols,self.readout(code)


class RawGraph(nn.Module):
    def __init__(self,depth,width=8):
        super().__init__()
        self.start=nn.Embedding(2,width)
        self.width=width
        self.layers=nn.ModuleList(Exchange(width) for _ in range(depth))

    def extend(self):
        self.layers.append(Exchange(self.width))

    def forward(self,x,z,q,*,detach_before=0,erase_latent=False,trace=False):
        b,n,d=x.shape
        c,k=z.size(-1),q.size(1)
        edges=(x>0).float().repeat_interleave(c*k,0)
        obs=z.mT.repeat_interleave(k,1).reshape(-1,n)
        query=q.repeat(1,c,1).reshape(-1,d)
        r=self.start((obs>0).long())
        s=self.start((query>0).long())
        old_r,old_s=r,s
        value=0.
        preds=[]
        states=[]
        for i,layer in enumerate(self.layers):
            if erase_latent:r,s=old_r,old_s
            if i==detach_before and i:r,s=r.detach(),s.detach()
            r,s,delta=layer(edges,r,s)
            value=value+delta
            if trace:
                preds.append(value.reshape(b,c,k).mT)
                states.append((r,s))
        return (preds,states) if trace else value.reshape(b,c,k).mT


class GraphStream(AdaptiveBasis):
    def __init__(self,seed=184071,max_depth=5,initial=2,grow=True,reuse=True):
        super().__init__(seed,max_depth,initial,grow,reuse)
        with torch.random.fork_rng(devices=[]):
            torch.manual_seed(seed)
            self.net=RawGraph(initial)
        self.optimizer=self._optimizer()
