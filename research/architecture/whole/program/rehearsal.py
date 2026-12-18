"""Learned interpretation with a differentiable observation of proposed behavior."""
from relation import *
from exposure import Exposure,location
from text_channel import Sensor,channel
MODES=['complete','untrained_sensor','no_rehearsal','no_world','local_only']
def knows_text(mode):return mode not in ('local_only','untrained_sensor')
def knows_rows(mode):return mode not in ('no_world','local_only')
def repeats(mode):return mode not in ('no_world','local_only','no_rehearsal')
class Signals:
    def __init__(self,d,mode):
        self.d=d
        self.exposure=Exposure(d) if knows_rows(mode) else None
        self.sensor=Sensor(d) if knows_text(mode) else None
    def batch(self,ids):
        b=self.d.batch(ids)
        if self.exposure is not None:self.exposure.view(ids,b)
        if self.sensor is not None:self.sensor.view(ids,b)
        return b

def effects(values,b,fields,log_active):
    """Expected matching rows from an independent categorical distribution per field."""
    c=fields.shape[1];locations=b['ptr'][:,:,0].long()
    normal=F.softplus(log_active)
    skip=torch.exp(-normal)
    probabilities=(values-normal.gather(1,locations)[:,:,None]).exp()
    code=b['cases'].long()
    weight=b['multiplicity'].to(values.dtype)
    # One row and one literal satisfy at most one comparison in the supported language.
    flat=probabilities.flatten(1)
    ids=3*torch.arange(values.shape[1])[None,None]+code.clamp(max=2)
    accepted=flat.gather(1,ids.flatten(1)).reshape_as(code)*(code<3)
    conditional=torch.bmm(accepted,F.one_hot(locations,c).to(values.dtype))+skip[:,None]
    left=F.pad(conditional[:,:,:-1].cumprod(2),(1,0),value=1.)
    right=F.pad(conditional[:,:,1:].flip(2).cumprod(2).flip(2),(0,1),value=1.)
    survival=left*right
    member=survival.gather(2,locations[:,None].expand(-1,len(conditional[0]),-1))
    response=member[:,:,:,None]*(code[:,:,:,None]==torch.arange(3))
    def summarize(x,wt):
        denom=wt.sum(1).clamp(min=1)
        n=(wt*x).sum(1)
        concentration=(wt*x.square()).sum(1)
        strongest=(x*(wt>0)).amax(1)
        return torch.stack([n,n/denom,concentration/(1+n),strongest],dim=-1)
    return summarize(survival,weight[:,:,None]),summarize(response,weight[:,:,None,None])

def compressed(x):return torch.cat([x[...,:1].log1p(),x[...,1:]],dim=-1)
def block(a,h,p=.12):
    return nn.Sequential(nn.Linear(a,h),nn.LayerNorm(h),nn.GELU(),nn.Dropout(p))
def output(a,h,n):return nn.Sequential(nn.Linear(a,h),nn.GELU(),nn.Dropout(.14),nn.Linear(h,n))
class Deliberate(nn.Module):
    def __init__(self,mode='complete'):
        super().__init__()
        assert mode in MODES
        self.mode=mode
        self.embed=Words()
        self.context=nn.Sequential(nn.Dropout(.14),nn.Linear(384,32),nn.LayerNorm(32))
        self.language=block(54+32,56)
        self.property=block(53+20+32,48)
        self.conv=nn.ModuleList(nn.Conv1d(56,56,3,padding=i,dilation=i)for i in [1,2])
        self.norm=nn.LayerNorm(56)
        self.msg=nn.Linear(56,56);self.global_score=nn.Linear(56,4)
        self.token=nn.Linear(56,24)
        self.field=nn.Linear(48,24)
        self.link=nn.Linear(13,24)
        self.focus=nn.Linear(24,4)
        self.slot=block(160+13,72)
        self.answer=nn.Linear(72,6)
        self.count=output(56+72,48,5)
        self.align=block(72+3*56+24+13+13,80)
        self.constraints=nn.Linear(80,3)
        self.residual=output(72+6+4+1,48,6)
        self.update=output(80+3+12+4+1,48,3)
        self.recount=output(56+72+5+5,48,5)
    def forward(self,b):
        cm,qm=b['cmask'],b['qmask']
        numq=qm.shape[1]
        q,c,v=b['q'],b['c'],b['v']
        ctxq=q.new_zeros((*q.shape[:2],32));ctxc=c.new_zeros((*c.shape[:2],32))
        sim=q.new_zeros((*c.shape[:2],numq))
        if knows_text(self.mode):
            ctxq=self.context(b['qcontext'])
            ctxc=self.context(b['ccontext'])
            sim=torch.bmm(F.normalize(b['ccontext'],dim=-1),F.normalize(b['qcontext'],dim=-1).transpose(1,2))
        edge=torch.cat([b['edge'],sim[...,None]],3)
        y=self.language(torch.cat([q,self.embed(b['qid']),ctxq],-1))*qm[:,:,None]
        info=b['field'] if knows_rows(self.mode)else c.new_zeros((*c.shape[:2],20))
        columns=self.property(torch.cat([c,masked_avg(self.embed(b['hid']),b['hmask'],2),ctxc,info],-1))*cm[:,:,None]
        for layer in self.conv:
            y=(y+F.gelu(layer(y.transpose(1,2)).transpose(1,2)))*qm[:,:,None]
        y=self.norm(y)*qm[:,:,None]
        pool=self.msg(y).view(*y.shape[:2],4,14)
        central=self.global_score(y).masked_fill(~qm[:,:,None],INF).softmax(1)
        summary=(central[...,None]*pool).sum(1).flatten(1)
        attention=self.token(y)[:,None]+self.field(columns)[:,:,None]+self.link(edge)
        rel=self.focus(torch.tanh(attention)).masked_fill(~qm[:,None,:,None],INF).softmax(2)
        focus=torch.einsum('bcqh,bqhd->bchd',rel,pool).flatten(2)
        peak=edge.masked_fill(~qm[:,None,:,None],INF).amax(2)
        hidden=self.slot(torch.cat([columns,focus,summary[:,None].expand(-1,cm.shape[1],-1),peak],2))
        a=self.answer(hidden)
        mean=torch.cat([summary,masked_avg(hidden,cm,1)],1)
        count=self.count(mean)
        col,start,end=b['ptr'].long().unbind(2)
        context=at(hidden,col)
        y0=F.pad(y,(0,0,1,1))
        left=at(y0,start)
        cursor=.5*(at(y,start)+at(y,end))
        right=at(y0,end+2)
        extra=b['literal']if knows_rows(self.mode)else v.new_zeros((*v.shape[:2],13))
        cue=edge[torch.arange(len(edge))[:,None],col,start]
        z=self.align(torch.cat([context,left,cursor,right,v,extra,cue],2))
        predicates=self.constraints(z)
        first=legal((a,predicates,count),b)
        _,g,_=reduce_choices(first,b)
        awareness=g.sigmoid()
        if repeats(self.mode):
            out,conds=effects(first[1],b,cm,g)
            simulated=compressed(out)
            if b.get('scramble',False):
                # Permuting observed effects within each input is a diagnostic only.
                simulated=simulated.flip(1)
                conds=conds.flip(1)
            measured=compressed(conds).flatten(2)
        else:
            simulated=c.new_zeros((*c.shape[:2],4))
            measured=v.new_zeros((*v.shape[:2],12))
        row_state=torch.cat([simulated,awareness[:,:,None]],-1)
        update_a=self.residual(torch.cat([hidden,a,row_state],2))
        update_v=self.update(torch.cat([z,predicates,measured,at(row_state,col)],2))
        update_k=self.recount(torch.cat([mean,count,masked_avg(row_state,cm,1)],1))
        final=legal((a+update_a,predicates+update_v,count+update_k),b)
        return first,final
def expense(first,last,b,g):
    return losses(last,b,g)+.35*losses(first,b,g,independent=True)
