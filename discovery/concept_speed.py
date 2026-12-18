"""Audit latency, transformations and the information in the learned metric."""
from .concept_final import *
from statistics import median
from .concept_policy import form

@torch.inference_mode()
def measure():
    torch.set_num_threads(2)
    m=load_joint()
    old=net("net")
    nxt=restore()
    rng=np.random.default_rng(4332)
    def clock(f):
        for _ in range(6):f()
        elapsed=[]
        for i in range(61):
            t=time.perf_counter_ns()
            f()
            elapsed.append((time.perf_counter_ns()-t)/1e6)
        return dict(median_ms=median(elapsed),p90_ms=float(np.quantile(elapsed,.90)))
    rows={}
    for count in [1,32,256]:
        a,b,c=tasks("router",[201])
        x,s,r=map(tensor,[a[:,:32],b[:,:32],c[:,:32]])
        q=tensor(rng.choice([-1.,1.],size=(1,count,12)))
        z=m.compile(x,s,r)
        def first():
            old(x.repeat_interleave(8,0),s.transpose(1,2).reshape(8,32),q.repeat_interleave(8,0))
        def second():
            read_logits(nxt,form(nxt,x,s),q)
        def full():return m.predict(x,s,r,q)
        def fast():return m.imagine(z,q)
        require(all(torch.equal(u,v)for u,v in zip(full(),fast())),"cache changed result")
        rows[str(count)]={name:clock(fn)for name,fn in [("query_first_state",first),("factored_state",second),("full",full),("cached",fast)]}
    x,y,r=tasks("circuit",list(range(64)))
    a,b,c,q=map(tensor,[x[:,:32],y[:,:32],r[:,:32],x[:,64:]])
    ref=m.predict(a,b,c,q)
    pm=rng.permutation(12);order=rng.permutation(32);effects=rng.permutation(8)
    alt=m.predict(a[:,order][:,:,pm],b[:,order][:,:,effects],c[:,order],q[:,:,pm])
    diff=float((ref[3]-alt[3]).abs().max())
    require(diff<.001,"order sensitivity")
    # Counterfactual negative control: deliberately break the connection
    # between actions and outcomes without altering the observed marginals.
    bad=m.predict(a,b[:,order],c[:,order],q)
    y=tensor(y[:,64:])
    def acc(p):return float((p*y>0).float().mean())
    # Can learned attention locate relevant inputs on new sparse functions?
    x=tensor(rng.choice([-1.,1.],size=(256,32,12)))
    idx=np.stack([rng.choice(12,3,replace=False)for _ in range(256)])
    val=x[torch.arange(256)[:,None],:,torch.tensor(idx)].sum(1).sign()
    ctx=m.form(x,val)
    importance=ctx[-1].mean(-1).topk(3).indices
    overlap=(importance[:,:,None]==tensor(idx)[:,None]).any(-1).sum(1)
    results=dict(timings=rows,permutation_max_logit_change=diff,ordered=acc(ref[0]),shuffled=acc(bad[0]),
        top_three_correct=float(overlap.float().mean()),all_three=int((overlap==3).sum()),tested=len(x))
    print(results)
    if not (DEST/"speed.json").exists():seal(DEST/"speed.json",results)
if __name__=="__main__":measure()
