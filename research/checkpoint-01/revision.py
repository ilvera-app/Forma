"""Post hoc integration test. Drop one observed slot and restore it from a real trace."""
from learn import read, Thought, np, torch, time
from mechanics import Edit, batch
X,E,t,Y,tr,va,te,gid=read()
torch.manual_seed(11)
model=Thought(16,1,2)
x=torch.Tensor(X);e=torch.Tensor(E)/15;y=torch.Tensor(Y)
opt=torch.optim.Adam(model.parameters(),lr=.009)
gen=np.random.default_rng(11)
for _ in range(400):
    ix=gen.choice(np.flatnonzero(tr),192,replace=False)
    loss=(model(x[ix],e[ix])-y[ix]).square().mean()
    opt.zero_grad();loss.backward();opt.step()
with torch.no_grad():
    # Keep one position masked until a new event supplies its actual output.
    # No claims about the quality of forecasts with missing data.
    x=x[te]; e=e[te]; n=len(x)
    rows=torch.arange(n); slot=rows%16
    oldx=x.clone(); oldx[rows,slot]=0
    olde=e.clone(); olde[rows,slot,:]=0; olde[rows,:,slot]=0
    h0=torch.tanh(model.init(oldx)+model.position)
    h0[rows,slot]=0
    h1=.5*h0+.5*torch.tanh(model.update(torch.cat((h0,olde@h0),dim=-1)))
    oldpool=h1.mean(1)
    # Exact state: initial row depends on own observed slot, message on its live neighbours.
    # A new edge is itself an input change, and requires a separate dependency on its adjacency row.
    changed=(olde!=e).any(2)
    changed[rows,slot]=True
    def node(k):return 'h'+str(k)
    total=0
    invalid=torch.zeros_like(changed)
    for ix in range(n):
        pos=int(slot[ix])
        old=batch({},[Edit('obs'+str(k),0,'absent' if k==pos else 'present','observed') for k in range(16)])
        links=[Edit('links'+str(k),0,tuple(np.flatnonzero(olde[ix,k].numpy())),'observed') for k in range(16)]
        old=batch(old,links)
        old=batch(old,[Edit(node(k),0,'old state','derived',(('obs'+str(k),1),('links'+str(k),1))) for k in range(16)])
        old=batch(old,[Edit('forecast',0,'old answer','derived',tuple((node(k),1) for k in range(16)))])
        writes=[Edit('obs'+str(pos),1,'present','observed')]
        for k in range(16):
            val=tuple(np.flatnonzero(e[ix,k].numpy()))
            if old['links'+str(k)].value!=val:writes.append(Edit('links'+str(k),1,val,'observed'))
        new=batch(old,writes)
        stale=[k for k in range(16) if not new[node(k)].valid]
        assert stale==np.flatnonzero(changed[ix].numpy()).tolist() and not new['forecast'].valid
        invalid[ix,stale]=True
        total+=len(stale)
    h0[rows,slot]=torch.tanh(model.init(x[rows,slot])+model.position[slot])
    rr,cc=torch.where(invalid)
    m=torch.bmm(e[rr,cc,None,:],h0[rr]).squeeze(1)
    v=h0[rr,cc]
    newh=.5*v+.5*torch.tanh(model.update(torch.cat((v,m),dim=1)))
    pool=oldpool.index_add(0,rr,(newh-h1[rr,cc])/16)
    pred=torch.sigmoid(model.head(pool)).reshape(n,2,128)
    full=model(x,e)
    delta=(pred-full).abs()
    print('cases, stale nodes, total nodes, fraction',n,total,n*16,total/(n*16))
    print('min median max affected',np.percentile(changed.sum(1).numpy(),[0,50,100]))
    print('max absolute forecast difference',delta.max().item(),'above 1e-6',int((delta>1e-6).sum()),'bitwise different',int((delta!=0).sum()))
    assert float(delta.max())<1e-6
    print('full score',np.mean([float((full[gid==g]-y[te][gid==g]).square().mean()) for g in np.unique(gid)]))

