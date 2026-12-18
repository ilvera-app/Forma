"""Non-autoregressive role proposal and exact log-partition in a constrained relation language."""
from records import *
import torch
from torch import nn
import torch.nn.functional as F
torch.set_num_threads(1)
torch.set_num_interop_threads(1)
torch.use_deterministic_algorithms(True)
INF=-1.e6
K=4
def tensors(batch):
    return {k:torch.from_numpy(a) for k,a in batch.items()}

def at(x,j):
    return x[torch.arange(x.shape[0])[:,None],j.long()]

def masked_avg(x,mask,axis):
    return (x*mask.unsqueeze(-1)).sum(axis)/mask.sum(axis,keepdim=True).clamp(min=1)

def legal(scores,b):
    s,v,n=scores
    c=b['c'][:,:,0]>0
    types=torch.tensor([True,False,False,True,False,False])
    good=(c[:,:,None]|types)&b['cmask'][:,:,None]
    s=s.masked_fill(~good,INF)
    positions=b['ptr'][...,0]
    value_ok=at(c,positions)
    valid=b['vmask'][:,:,None]&(value_ok[:,:,None]|torch.tensor([True,False,False]))
    return s,v.masked_fill(~valid,INF),n

def reduce_choices(scores,b):
    output,value,n=scores
    s=output.logsumexp(2)
    field=b['ptr'][:,:,0]
    ids=torch.arange(s.shape[1])
    v=value.logsumexp(2).unsqueeze(1).expand(-1,len(ids),-1)
    f=v.masked_fill(field[:,None]!=ids[None,:,None],INF).logsumexp(2)
    return s,f,n

def partition(scores,b):
    s,f,n=reduce_choices(scores,b)
    # Product semiring with the projection count restricted to zero or one.
    a=torch.full_like(n,INF)
    a[:,0]=0
    h=torch.full_like(a,INF)
    empty=torch.full_like(a[:,:1],INF)
    for i in range(s.shape[1]):
        t=f[:,i:i+1]
        h=torch.logaddexp(torch.logaddexp(h,torch.cat([empty,h[:,:-1]+t],1)),a+s[:,i:i+1])
        a=torch.logaddexp(a,torch.cat([empty,a[:,:-1]+t],1))
    return (h+n).logsumexp(1)

def observed(scores,y):
    output,value,n=scores
    selected=output.flatten(1).gather(1,y[:,:1])
    op=value.flatten(1).gather(1,y[:,2:].clamp(min=0))
    return (selected+n.gather(1,y[:,1:2])).flatten()+(op*(y[:,2:]>=0)).sum(1)

def losses(scores,b,y,independent=False):
    a,v,n=scores
    if not independent:return partition(scores,b)-observed(scores,y)
    # Separate presence score per field, including the no-condition class.
    _,f,_=reduce_choices(scores,b)
    return a.flatten(1).logsumexp(1)+n.logsumexp(1)+F.softplus(f).sum(1)-observed(scores,y)

def decode(scores,b):
    """Batched maximum. Only candidate indexes, no target fields enter this operation."""
    s,v,n=scores
    sel,agg=s.max(2)
    val,operation=v.max(2)
    fields=b['ptr'][:,:,0]
    size=sel.shape[1]
    cols=torch.arange(size)
    best,which=val[:,None].expand(-1,size,-1).masked_fill(fields[:,None]!=cols[None,:,None],INF).max(2)
    # Compare each possible projection and count. Exclude its own field.
    t=best[:,None].expand(-1,size,-1).masked_fill(torch.eye(size,dtype=torch.bool)[None],INF)
    r=t.argsort(dim=2,descending=True,stable=True)[:,:,:K]
    delta=t.gather(2,r)
    summed=F.pad(delta.cumsum(2),(1,0))
    z=summed+n[:,None,:summed.shape[2]]+sel[:,:,None]
    indices=z.flatten(1).argmax(1)
    chosen=indices//z.shape[2]
    count=indices%z.shape[2]
    rows=torch.arange(len(sel))
    target=chosen*6+agg[rows,chosen]
    atoms=r[rows,chosen]
    value_ids=which.gather(1,atoms)
    terms=value_ids*3+operation.gather(1,value_ids)
    terms=terms.masked_fill(torch.arange(terms.shape[1])[None]>=count[:,None],-1)
    terms=F.pad(terms,(0,K-terms.shape[1]),value=-1)
    y=torch.cat((target[:,None],count[:,None],terms),axis=1)
    return y,observed(scores,y)

def asprogram(d,j,y):
    return d.program(j,y[0],[(v//3,v%3) for v in y[2:] if v>=0])

def matches(y,true):
    return (y[:,:2]==true[:,:2]).all(1)&(y[:,2:].sort(1).values==true[:,2:].sort(1).values).all(1)

class Words(nn.Module):
    def __init__(self):
        super().__init__()
        self.word=nn.Embedding(16002,24,padding_idx=0)
        self.sub=nn.Embedding(2049,8,padding_idx=0)
        self.dropout=nn.Dropout(.18)
    def forward(self,i):
        return self.dropout(torch.cat([self.word(i[...,0]),self.sub(i[...,1:]).flatten(-2)],dim=-1))

class Reader(nn.Module):
    def __init__(self,mode='shared'):
        super().__init__()
        self.mode=mode
        self.embed=Words()
        self.token=nn.Sequential(nn.Linear(40+14,48),nn.LayerNorm(48),nn.GELU())
        self.conv=nn.ModuleList(nn.Conv1d(48,48,3,padding=i,dilation=i)for i in [1,2])
        self.norm=nn.LayerNorm(48)
        self.header=nn.Sequential(nn.Linear(40+13,40),nn.LayerNorm(40),nn.GELU())
        self.to_query=nn.Linear(48,24)
        self.to_slot=nn.Linear(40,24)
        self.link=nn.Linear(12,24)
        self.score=nn.Linear(24,4)
        self.msg=nn.Linear(48,48)
        self.focus=nn.Linear(48,4)
        self.action=nn.Sequential(nn.Linear(48+40+48+12,64),nn.GELU(),nn.Dropout(.16),nn.Linear(64,6))
        self.select_count=nn.Sequential(nn.Linear(48+40+48,48),nn.GELU(),nn.Linear(48,K+1))
        self.condition=nn.Sequential(nn.Linear(48+40+48+24+48*3,80),nn.GELU(),nn.Dropout(.16),nn.Linear(80,3))
    def forward(self,b):
        qmask=b['qmask'];cmask=b['cmask']
        x=b['q'];edge=b['edge'];c=b['c'];v=b['v']
        if self.mode=='weak':
            x=x.clone();x[:,:,12:]=0
            c=c.clone();c[:,:,2:]=0
            v=v.clone();v[:,:,:9]=0;v[:,:,15]=0;v[:,:,23]=0
            edge=torch.zeros_like(edge)
        emb=self.embed(b['qid'])
        header=masked_avg(self.embed(b['hid']),b['hmask'],2)
        q=self.token(torch.cat([emb,x],dim=2))*qmask[:,:,None]
        h=self.header(torch.cat([header,c],dim=2))*cmask[:,:,None]
        if self.mode!='shallow':
            for layer in self.conv:
                q=(q+F.gelu(layer(q.transpose(1,2)).transpose(1,2)))*qmask[:,:,None]
            q=self.norm(q)*qmask[:,:,None]
        # All slots look at the same question simultaneously. No gold alignment or output prefix.
        values=self.msg(q).view(*q.shape[:2],4,12)
        coarse=self.focus(q).masked_fill(~qmask[:,:,None],INF).softmax(1)
        overview=(coarse[:,:,:,None]*values).sum(1).flatten(1)
        edge_summary=edge.amax(2)
        if self.mode=='shallow':
            focus=masked_avg(q,qmask,1)[:,None].expand(-1,h.shape[1],-1)
        else:
            rel=self.to_query(q)[:,None]+self.to_slot(h)[:,:,None]+self.link(edge)
            weights=self.score(torch.tanh(rel)).masked_fill(~qmask[:,None,:,None],INF).softmax(2)
            focus=torch.einsum('bcqh,bqhd->bchd',weights,values).flatten(2)
        context=torch.cat([h,focus,overview[:,None].expand(-1,h.shape[1],-1)],dim=2)
        out=self.action(torch.cat([context,edge_summary],dim=2))
        summary=torch.cat([overview,masked_avg(h,cmask,1),masked_avg(focus,cmask,1)],dim=1)
        number=self.select_count(summary)
        col,start,end=b['ptr'].long().unbind(2)
        before=at(q,(start-1).clamp(min=0))*(start>0)[:,:,None]
        after=at(q,(end+1).clamp(max=q.shape[1]-1))*((end+1)<qmask.sum(1,keepdim=True))[:,:,None]
        central=.5*(at(q,start)+at(q,end))
        val=self.condition(torch.cat([at(context,col),v,before,central,after],dim=2))
        return legal((out,val,number),b)
