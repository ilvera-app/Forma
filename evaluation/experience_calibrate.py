from evaluation.experience_general import *
from discovery.reliability import Partner
from discovery.diverse_training import practice,KINDS
from discovery.associative import experiences
from discovery.terminal import F
def fit():
    torch.manual_seed(11028)
    torch.set_num_threads(2)
    m=Partner()
    m.load_state_dict(bundle().state_dict(),strict=False)
    m.previous=load_joint()
    data=[]
    for i in range(128):
        items=[practice(k,721901+len(KINDS)*i+j)for j,k in enumerate(KINDS)]
        x,z,r=[torch.tensor(np.stack(t),dtype=torch.float32)for t in zip(*items)]
        a,b,q,y=experiences(5,k=16)
        u=torch.cat([b,y],1)
        w=torch.randn(5,8,2)*(torch.rand(5,8,2)<.5)
        x=torch.cat([x,torch.cat([a,q],1)])
        z=torch.cat([z,u])
        r=torch.cat([r,torch.where(u@w>0,1.,-1.)])
        features,v,s=m.measures(x[:,:32],z[:,:32],r[:,:32],x[:,32:])
        data.append((features,v,s,z[:,32:],(r[:,32:]>0).all(-1).float()))
    info,v,s,y,target=map(torch.cat,zip(*data))
    opt=torch.optim.AdamW(m.select.parameters(),lr=.01)
    for j in range(400):
        g=m.select(info)
        p=(g[:,None]*s).sum(-1).clamp(1.e-6,1-1.e-6)
        value=(g[:,None,None]*v).sum(-1)
        loss=F.binary_cross_entropy(p,target)+.65*F.softplus(-value*y).mean()
        opt.zero_grad()
        loss.backward()
        opt.step()
    print("training",len(info),loss.item(),g.mean(0).tolist())
    buf=io.BytesIO()
    torch.save(m.state_dict(),buf)
    atomic(P/"partner.pt",buf.getvalue())
    seal(D/"partner.json",dict(files=[sha(__file__),sha(HOME/"discovery/reliability.py"),sha(P/"world.pt"),
        sha(HOME/"discovery/diverse_training.py"),sha(STATE/"neural_core/joint-2200.pt")],sha=sha(P/"partner.pt"),
        n=len(info),parameters=sum(t.numel()for t in m.parameters())))
if __name__=="__main__":fit()
