"""Unified training over latent computations and preference consequences."""
from .cache_fit import *
from .concept_policy import form
def read_logits(m,ctx,q):
    h,k=ctx
    b,t,d=q.shape
    return m.read(h,q.repeat_interleave(k,0)).reshape(b,k,t).transpose(1,2).contiguous()
class Joint(CachedWorld):
    def __init__(self):
        super().__init__()
        self.fusion=nn.Sequential(nn.Linear(14,32),nn.SiLU(),nn.Linear(32,16),nn.SiLU(),nn.Linear(16,3))
    def compile(self,x,s,r):
        return form(self,x,s),form(self,s,r),form(self,x,r)
    def imagine(self,contexts,q):
        a,b,c=contexts
        s=read_logits(self,a,q)
        t=torch.tanh(s/2)
        planned=read_logits(self,b,t)
        direct=read_logits(self,c,q)
        # Reuse the gate's assessment of the underlying computation.
        quality=a[0][3].view(len(q),a[1],-1).mean(1)
        features=torch.stack([planned.abs(),direct.abs(),torch.sign(planned*direct),
                  t.abs().mean(-1,keepdim=True).expand_as(direct),
                  t.abs().amin(-1,keepdim=True).expand_as(direct),
                  t.square().mean(-1,keepdim=True).expand_as(direct)],-1)
        info=quality[:,None,None].expand(-1,q.shape[1],c[1],-1)
        params=self.fusion(torch.cat([features,info],-1))
        weight=params[:,:,:,0].sigmoid()
        confidence=F.softplus(params[:,:,:,1])
        fused=(weight*planned+(1-weight)*direct)*confidence
        return s,planned,direct,fused,params[:,:,:,2].mean(2)
    def predict(self,x,s,r,q):return self.imagine(self.compile(x,s,r),q)

def rules(x,k,rng):
    # Random sparse latent gates with continuous and discrete responses.
    b,n,d=x.shape
    def rand(*dims):return torch.randn(*dims,generator=rng)
    weights=rand(b,d,k)
    cut=torch.rand(b,1,k,generator=rng)*.50+.035
    mask=torch.rand(b,d,k,generator=rng)<cut
    mask.scatter_(1,torch.randint(d,(b,1,k),generator=rng),True)
    weights*=mask
    def normalize(w):return F.normalize(w,dim=1)
    a=x.bmm(normalize(weights))
    other=x.bmm(normalize(rand(b,d,k)*(torch.rand(b,d,k,generator=rng)<cut)))
    f=torch.rand(b,1,k,generator=rng)
    # No evaluation generators or hidden outputs are used.
    z=torch.where(f<.25,a*other,torch.where(f<.42,a+.7*other.square(),a))
    z=torch.where(f<.09,torch.sin(3*z),z)
    z=z-z.quantile(.5,dim=1,keepdim=True)+.22*rand(b,1,k)
    return (z>0).float()*2-1

def draw(b,n,d,rng):
    z=torch.rand(b,n,d,generator=rng)*2-1
    categorical=(z>torch.rand(b,1,d,generator=rng)*1.5-.75).float()*2-1
    numeric=torch.rand(b,1,d,generator=rng)<.24
    x=torch.where(numeric,z,categorical)
    return x

def latent_batch(b,n,d,rng):
    x=draw(b,n,d,rng)
    s=rules(x,8,rng)
    r=rules(s,2,rng)
    # Include worlds with intrinsically poor observability.
    noise=torch.rand(b,1,1,generator=rng)<.14
    s=torch.where(noise,torch.randint(2,s.shape,generator=rng).float()*2-1,s)
    return x,s,r

def train():
    torch.set_num_threads(3)
    torch.manual_seed(9842)
    model=Joint()
    model.load_state_dict(restore().state_dict(),strict=False)
    opt=torch.optim.AdamW([dict(params=model.fusion.parameters(),lr=.004),
             dict(params=[v for k,v in model.named_parameters()if not k.startswith("fusion.")],lr=.00045)],weight_decay=.005)
    rng=torch.Generator().manual_seed(774399)
    dims=random.Random(44)
    steps=2200
    start=time.perf_counter()
    logs=[]
    total=0.
    for i in range(steps+1):
        if i in (0,250,1000,2200):
            buf=io.BytesIO()
            torch.save(model.state_dict(),buf)
            f=WEIGHTS/f"joint-{i}.pt"
            require(not f.exists(),"preserve checkpoint")
            atomic(f,buf.getvalue())
            logs.append(dict(step=i,episodes=i*10,sha=sha(f),elapsed=time.perf_counter()-start,loss=total/max(i,1)))
            seal(DEST/f"joint-{i}.json",logs[-1])
            print(logs[-1],flush=True)
        if i==steps:break
        n=dims.choice([12,24,32,32,48,64])
        d=dims.choice([8,12,12,16,24,32])
        x,s,r=latent_batch(10,n+8,d,rng)
        a,b,c,f,g=model.predict(x[:,:n],s[:,:n],r[:,:n],x[:,n:])
        labels=r[:,n:]
        response=s[:,n:]
        def loss(u,v):return F.softplus(-v*u).mean()
        desired=read_logits(model,form(model,s[:,:n],r[:,:n]),s[:,n:])
        # Balanced solo conditional replay prevents the planner from making
        # the latent channels into a private code that no longer predicts effects.
        aux=draw(24,n+8,d,rng)
        val=rules(aux,1,rng)
        pred=read_logits(model,form(model,aux[:,:n],val[:,:n]),aux[:,n:])
        ok=(labels*f.detach()>0).all(2).float()
        risk=F.binary_cross_entropy_with_logits(g,ok)
        objective=loss(a,response)+.55*loss(desired,labels)+.65*loss(pred,val[:,n:])+.65*loss(f,labels)+.20*loss(c,labels)+.10*risk
        opt.zero_grad(set_to_none=True)
        objective.backward()
        nn.utils.clip_grad_norm_(model.parameters(),.6)
        opt.step()
        total+=objective.item()
    seal(DEST/"joint.json",dict(files={q:sha(HOME/"discovery"/q)for q in ["concept_joint.py","concept_policy.py","concept_cache.py"]},
             parameters=sum(v.numel()for v in model.parameters()),parent=sha(DEST/"fast.json"),log=logs))

def load_joint(step=2200):
    model=Joint()
    f=WEIGHTS/f"joint-{step}.pt"
    require(sha(f)==read(DEST/f"joint-{step}.json")["sha"],"changed")
    model.load_state_dict(torch.load(f,map_location="cpu",weights_only=True))
    return model.eval()
if __name__=="__main__":train()
