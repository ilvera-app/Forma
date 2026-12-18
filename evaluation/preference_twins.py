"""Two conventions, identical equipment log. Only the accept/reject bits change."""
from .coupled_trial import *
from .coupled_owner import transition
R=D/"twins"
F=P/"twins"
def task(name,seed):
    rng=np.random.default_rng(seed)
    perm=rng.permutation(6)
    flip=rng.integers(2,size=6).astype(bool)
    order=rng.permutation(4)
    reverse=rng.integers(2,size=4).astype(bool)
    encode=lambda z:2.*(z[...,perm]^flip)-1
    event=lambda u:2.*(u[...,order]^reverse)-1
    x=((rng.choice(1024,80,replace=False)[:,None]>>np.arange(10))&1).astype(bool)
    z,u=x[:64,:6],x[:64,6:]
    # A and B have different actuator conventions and state effects.
    delta=np.zeros(4,bool)
    delta[rng.integers(4)]=True
    inversion=np.zeros(6,bool)
    inversion[rng.integers(6)]=True
    def step(state,action,style):
        if style:return transition(name,state,action^delta)^inversion
        return transition(name,state,action)
    origin=rng.permutation(np.arange(64)%2)
    responses=np.where(origin[:,None]==1,step(z,u,1),step(z,u,0))
    # Reviews certify the choice of process, even if an individual result is coincidentally identical.
    q=x[64:,:6]
    events=rng.integers(2,size=(16,12,4)).astype(bool)
    events[:,0]=x[64:,6:]
    def truth(style):
        current=q
        values=[]
        for a in events.transpose(1,0,2):
            current=step(current,a,style)
            values.append(encode(current))
        return np.stack(values,1)
    return (encode(z),event(u),encode(responses),origin,encode(q),event(events)),(truth(0),truth(1))
def plan():
    files=[sha(__file__),sha(HOME/"evaluation/coupled_owner.py"),sha(HOME/"discovery/consequence_gate.py"),
         sha(P/"metric/3000.pt"),sha(P/"coupled/2400.pt"),sha(P/"gate/500.pt")]
    path=R/"design.json"
    if not path.exists():
        seal(path,dict(files=files,seeds={k:[secrets.randbits(51)for _ in range(32)]for k in WORLDS},
            primary="Exact final state on both conventions per query. Compare against previous neural predictor with the same accepted evidence and against ignoring review. Report all domains."))
    s=read(path)
    require(s["files"]==files,"versions")
    return s
@torch.inference_mode()
def simulate(net,inputs,style):
    z,e,y,approved,state,events=inputs
    x=torch.cat([z,e],-1)
    if style is not None:
        mask=approved==style
        x=x[mask].reshape(len(z),32,10)
        y=y[mask].reshape(len(z),32,6)
    states=[]
    for event in events.unbind(2):
        v=net.predict(x,y,y,torch.cat([state,event],-1))
        state=torch.where(v>0,1.,-1.)
        states.append(state)
    return pack(torch.stack(states,2))
def group(k,jobs,part):
    return [torch.tensor(np.stack(a),dtype=torch.float32)for a in zip(*(task(k,j)[part]for j in jobs))]
def run(s):
    torch.set_num_threads(3)
    g=weights("metric",3000,Metric)
    net=Forecast(g,weights("coupled",2400,Coupled),weights("gate",500,Gate))
    old=Prior()
    output={}
    for k,jobs in s["seeds"].items():
        rows=[]
        for j in range(0,len(jobs),8):
            inputs=group(k,jobs[j:j+8],0)
            cold=simulate(net,inputs,None)
            rows.append(dict(no_review=[cold,cold],prior=[simulate(old,inputs,i)for i in [0,1]],
                             adaptive=[simulate(net,inputs,i)for i in [0,1]]))
        output[k]={tag:np.concatenate([r[tag]for r in rows],1).tolist()for tag in rows[0]}
        print(k,flush=True)
    seal(R/"lock.json",dict(protocol=key(s),answers=seal(F/"pred.json",output)))
def score(s):
    require(read(R/"lock.json")==dict(protocol=key(s),answers=sha(F/"pred.json")),"lock")
    output=read(F/"pred.json")
    tables={}
    for k,jobs in s["seeds"].items():
        truth=np.stack(list(map(pack,group(k,jobs,1))))
        diff=truth[0]!=truth[1]
        tables[k]={}
        for tag,pred in output[k].items():
            hit=truth==np.asarray(pred)
            paired=hit.all(0)
            tables[k][tag]=dict(first=float(hit[...,0].mean()),final=float(hit[...,-1].mean()),
                 both=float(paired[...,-1].mean()),different=int(diff[...,-1].sum()),
                 both_different=float(paired[...,-1][diff[...,-1]].mean())if diff[...,-1].any()else None,
                 full=float(paired.all(-1).mean()))
    macro={tag:{m:float(np.mean([tables[k][tag][m]for k in WORLDS]))for m in ["first","final","both","full"]}for tag in output[k]}
    print(macro)
    seal(R/"scores.json",dict(worlds=tables,macro=macro))
if __name__=="__main__":
    s=plan()
    if sys.argv[1]=="run":run(s)
    score(s)
