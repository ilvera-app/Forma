"""A neural participant proposal and a normalized operation tree."""
from algebra import *
from labels import OPS,get
MODES=['joint','no_links','separate','scratch','scrambled','flat']
SEEDS=[239,401,733,811,977]
def boundaries(x):return np.r_[0,np.cumsum(x)]
class SetData:
    def __init__(self,k):
        self.split=k;root=path(k)
        record=ensure(k)
        self.map={p[:-4]:np.load(root/p,allow_pickle=False,mmap_mode='r')for p in record['arrays']}
        self.length,self.width=self.map['size'].T
        self.n=len(self.length)
        self.q=boundaries(self.length);self.c=boundaries(self.width)
        self.link=boundaries(self.width*self.length);self.graph=boundaries(self.width**2)
        self.terms=boundaries(self.map['lengths'])
        assert self.link[-1]==len(self.map['links'])and self.terms[-1]==len(self.map['tid'])
    def batch(self,ids):
        b={}
        for tag,w,starts,fields in [('q',self.length,self.q,['q','tokens','features']),('c',self.width,self.c,['tables','headers','lengths'])]:
            mask=np.arange(w[ids].max())[None]<w[ids,None]
            loc=np.where(mask,starts[ids,None]+np.arange(mask.shape[1]),0)
            b[tag+'mask']=mask
            for f in fields:
                b[f]=self.map[f][loc]
                b[f][~mask]=0
        m=b['cmask']
        w=b['qmask']
        c=np.arange(m.shape[1])
        q=np.arange(w.shape[1])
        positions=self.link[ids,None,None]+c[None,:,None]*self.length[ids,None,None]+q[None,None,:]
        fit=m[:,:,None]&w[:,None]
        b['edge']=self.map['links'][np.where(fit,positions,0)]
        b['edge'][~fit]=0.
        matrix=self.graph[ids,None,None]+c[None,:,None]*self.width[ids,None,None]+c[None,None,:]
        b['adj']=self.map['graph'][np.where(m[:,:,None]&m[:,None],matrix,0)]
        b['adj'][~(m[:,:,None]&m[:,None])]=0.
        hi=np.arange(b['lengths'].max())
        pointers=self.terms[loc][:,:,None]+hi[None,None,:]
        b['names']=self.map['tid'][np.where(hi[None,None,:]<b['lengths'][:,:,None],pointers,0)]
        b['names'][hi[None,None,:]>=b['lengths'][:,:,None]]=0
        return {k:torch.from_numpy(a.astype('f') if a.dtype==np.float16 else a)for k,a in b.items()}
    def batches(self,ids=None,size=88,seed=None):
        data=np.arange(self.n)if ids is None else np.asarray(ids)
        if seed!=None:
            rng=np.random.default_rng(seed)
            data=rng.permutation(data)
        keys=np.lexsort((self.length[data]//6,self.width[data]//3))
        data=data[keys]
        parts=[data[k:k+size] for k in range(0,len(data),size)]
        if seed!=None:rng.shuffle(parts)
        yield from parts

class Answers:
    def __init__(self,d,shuffled=False):
        if d.split not in ('fit','dev'):raise ValueError('no withheld grades')
        y=get(d.split)
        self.ok=np.array([v is not None for v in y])
        self.sources=np.zeros((len(y),d.width.max()),dtype='f')
        self.ops=np.zeros((len(y),len(OPS)),dtype='f')
        for i,v in enumerate(y):
            if v is not None:
                self.sources[i,v['tables']]=1.
                self.ops[i]=v['ops']
        if shuffled:
            assert d.split=='fit'
            rng=np.random.default_rng(10875)
            for w in set(d.width):
                where=np.flatnonzero(self.ok&(d.width==w))
                ix=rng.permutation(where)
                self.sources[where]=self.sources[ix]
                self.ops[where]=self.ops[ix]
    def batch(self,i,w):
        return torch.from_numpy(self.sources[i,:w]),torch.from_numpy(self.ops[i])

def layer(p,q,d=.12):
    return nn.Sequential(nn.Linear(p,q),nn.LayerNorm(q),nn.GELU(),nn.Dropout(d))
def avg(x,mask):
    return (x*mask[...,None]).sum(1)/mask.sum(1,keepdim=True).clamp(min=1)
def maximum(x,mask):
    return x.masked_fill(~mask[:,:,None],NEG).amax(1)

class Participant(nn.Module):
    def __init__(self,mode):
        super().__init__()
        self.mode=mode
        self.word=nn.Embedding(16385,24,padding_idx=0)
        self.sub=nn.Embedding(2049,8,padding_idx=0)
        self.context=nn.Sequential(nn.Dropout(.16),nn.Linear(384,40),nn.LayerNorm(40))
        self.property=nn.Sequential(nn.Dropout(.14),nn.Linear(768,40),nn.LayerNorm(40))
        self.question=layer(11+40+40,64)
        self.head=layer(14+24+40,48)
        self.dropout=nn.Dropout(.22)
        self.conv=nn.ModuleList(nn.Conv1d(64,64,3,padding=i,dilation=i)for i in [1,2])
        self.norm=nn.LayerNorm(64)
        self.val=nn.Linear(64,64)
        self.asks=nn.Linear(64,4)
        self.left=nn.Linear(64,24)
        self.right=nn.Linear(48,24)
        self.links=nn.Linear(10,24)
        self.heat=nn.Linear(24,4)
        self.fields=layer(48+64+10+64,64)
        self.connections=nn.ModuleList(layer(128,64)for i in range(2))
        self.support=nn.Linear(64,1)
        self.scene=layer(64*5,96)
        self.count_bias=nn.Embedding(9,24)
        self.assignments=layer(96+24+3,80)
        self.rank=nn.Linear(80,1)
        self.intent=nn.Linear(80,len(OPS)*2)
    def forward(self,b):
        qm=b['qmask'];cm=b['cmask'];batch,columns=cm.shape
        tok=b['tokens'].long()
        word=torch.cat([self.word(tok[:,:,0]),self.sub(tok[:,:,1:]).flatten(2)],2)
        title=self.word(b['names']).sum(2)/b['lengths'][:,:,None].clamp(min=1)
        side=b['tables'];edge=b['edge'];adj=b['adj']
        if self.mode=='scratch':
            tq=word.new_zeros((*qm.shape,40));tc=word.new_zeros((*cm.shape,40))
            edge=edge.clone();edge[:,:,:,4:6]=0
        else:tq=self.context(b['q']);tc=self.property(b['headers'])
        if self.mode=='no_links':
            adj=torch.zeros_like(adj);side=side.clone();side[:,:,12]=0
        h=self.head(torch.cat([side,self.dropout(title),tc],2))*cm[:,:,None]
        q=self.question(torch.cat([b['features'],self.dropout(word),tq],2))*qm[:,:,None]
        for conv in self.conv:
            q=(q+F.gelu(conv(q.transpose(1,2)).transpose(1,2)))*qm[:,:,None]
        q=self.norm(q)*qm[:,:,None]
        v=self.val(q).view(batch,-1,4,16)
        weights=self.asks(q).masked_fill(~qm[:,:,None],NEG).softmax(1)
        whole=(weights[...,None]*v).sum(1).flatten(1)
        relation=self.left(q)[:,None]+self.right(h)[:,:,None]+self.links(edge)
        active=self.heat(torch.tanh(relation)).masked_fill(~qm[:,None,:,None],NEG).softmax(2)
        focused=torch.einsum('bcqh,bqhd->bchd',active,v).flatten(2)
        connected=self.fields(torch.cat([h,focused,edge.masked_fill(~qm[:,None,:,None],NEG).amax(2),
                                   whole[:,None].expand(-1,columns,-1)],2))*cm[:,:,None]
        transition=adj/adj.sum(2,keepdim=True).clamp(min=1.)
        for step in self.connections:
            message=torch.bmm(transition,connected)
            connected=(connected+step(torch.cat([connected,message],2)))*cm[:,:,None]
        s=self.support(connected).squeeze(2).masked_fill(~cm,NEG)
        common=self.scene(torch.cat([whole,avg(q,qm),maximum(q,qm),avg(connected,cm),maximum(connected,cm)],1))
        nums=torch.arange(1,columns+1)[None].expand(batch,-1)
        size=cm.sum(1,keepdim=True)
        distribution=torch.stack([nums.log(),nums/size,torch.log(size.float()).expand(-1,columns)],2)
        roles=self.assignments(torch.cat([common[:,None].expand(-1,columns,-1),self.count_bias(nums.clamp(max=8)),distribution],2))
        counts=self.rank(roles).squeeze(2).masked_fill(nums>size,NEG)
        scores=self.intent(roles).view(batch,columns,len(OPS),2)
        if self.mode=='separate':scores=scores[:,:1,:,:1].expand(-1,columns,-1,2)
        if self.mode=='flat':scores=scores[:,:,:,:1].expand(-1,-1,-1,2)
        return s,counts,scores
