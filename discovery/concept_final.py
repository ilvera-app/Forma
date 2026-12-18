"""Final tests after joint training. Results at cold start, after data and after learning the joint loss."""
from .concept_joint import load_joint,read_logits
from .concept_confirm import tasks,KINDS
from .concept_transfer import design as old_design
from .concept_policy import restore,p
from .concept_agent import *
from .measured_trial import metrics
from .measured_data import DIR
import secrets
T=DEST/"joint_eval"
P=WEIGHTS/"joint_eval"
def design():
    f=T/"trial.json"
    files={**sources(),**{k:sha(HOME/"discovery"/k)for k in ["concept_cache.py","cache_fit.py","concept_policy.py","concept_worlds.py","concept_confirm.py","concept_agent.py","concept_joint.py","concept_final.py"]}}
    if not f.exists():
        seal(f,dict(files=files,training=sha(DEST/"joint.json"),systems=sha(DEST/"transfer-data.json"),
            primary="one chosen action satisfying both goals, all four structured families pooled; separate noise. Software settings absent from first evaluation",
            seeds={k:[secrets.randbits(48)for _ in range(256)]for k in KINDS},rng=secrets.randbits(48)))
    pin=read(f)
    require(pin["files"]==files and pin["training"]==sha(DEST/"joint.json")and pin["systems"]==sha(DEST/"transfer-data.json"),"changed")
    return pin

@torch.inference_mode()
def decide_batch(m,old,x,y,r,q):
    def scores(a,b,c):
        st,planned,direct,fused,g=m.predict(tensor(a),tensor(b),tensor(c),tensor(q))
        p=fused.sigmoid()
        return st,planned.sigmoid(),direct.sigmoid(),p,g.sigmoid()
    def choose(s,t=None):
        value=s.prod(2)
        top=value.argmax(1)
        if t is None:t=value
        return np.stack([top,t[np.arange(len(top)),top]],1).tolist()
    s,v,d,f,g=scores(x,y,r)
    scores0={"joint":choose(f.numpy(),g.numpy()),"direct":choose(d.numpy()),"chain":choose(v.numpy())}
    s0=p(old,x,y,q)
    scores0["previous"]=choose(p(old,y,r,2*s0-1))
    for k in ["linear","kernel","forest"]:
        _,pr,_=decide(k,x,y,q,y,r)
        scores0[k]=choose(pr)
    for n in [8,16]:
        _,_,_,t,w=scores(x[:,:n],y[:,:n],r[:,:n])
        scores0[str(n)]=choose(t.numpy(),w.numpy())
    return dict(actions=scores0,state=s.sigmoid().numpy().round(5).tolist(),intent=f.numpy().round(5).tolist(),reliability=g.numpy().round(5).tolist())

def new_rows(i):
    prev=old_design()
    pin=design()
    item=read(DEST/"transfer-data.json")[i]
    file=DIR/(item["name"]+".csv")
    require(sha(file)==item["sha"],"measured file")
    data=np.loadtxt(file,skiprows=1,delimiter=",")
    x=data[:,:-1]
    _,first,num=np.unique(x,axis=0,return_index=True,return_counts=True)
    order=np.random.default_rng(prev["seed"]+i).permutation(first[num==1])
    ids=np.random.default_rng(pin["rng"]+i).permutation(order[1952:])
    n=min(12,(len(ids)-32)//128)
    require(n>0 and not set(ids)&set(order[:1952]),"overlap")
    threshold=np.median(data[ids[:32],-1])
    use=ids[32:32+128*n].reshape(n,128)
    a=x[use]
    encoded=np.zeros_like(a)
    for j in range(a.shape[-1]):
        levels=np.unique(a[:,:,j])
        if len(levels)>1:encoded[:,:,j]=np.searchsorted(levels,a[:,:,j])*2/(len(levels)-1)-1
    return item["name"],encoded,(data[use,-1:]<=threshold).astype(float)*2-1,use

@torch.inference_mode()
def run():
    pin=design()
    m=load_joint()
    old=restore()
    for i in range(5):
        name,x,y,ids=new_rows(i)
        out={}
        for n in [16,32,64]:
            a,b,q=x[:,:n],y[:,:n],x[:,64:]
            for tag in ["joint","previous","linear","kernel","forest"]:
                pred=p(m if tag=="joint"else old,a,b,q)if tag in ("joint","previous")else predict(tag,a,b,q)
                out[f"{tag}/{n}"]=pred[:,:,0].round(6).tolist()
        seal(P/f"{name}.json",dict(pin=sha(T/"trial.json"),ids=key(ids.tolist()),predictions=out))
    for kind in KINDS:
        x,y,r=tasks(kind,pin["seeds"][kind])
        chunks=[]
        for i in range(0,len(x),16):
            s=slice(i,i+16)
            chunks.append(decide_batch(m,old,x[s,:32],y[s,:32],r[s,:32],x[s,64:]))
        seal(P/f"{kind}.json",dict(pin=sha(T/"trial.json"),chunks=chunks))
        print(kind,flush=True)

def grade():
    pin=design()
    names=[v["name"]for v in read(DEST/"transfer-data.json")]
    files={name:sha(P/f"{name}.json")for name in KINDS+names}
    seal(T/"lock.json",files)
    def packet(name):
        f=P/f"{name}.json"
        data=read(f)
        require(data["pin"]==sha(T/"trial.json")and sha(f)==files[name],"predictions changed")
        return data
    systems={}
    for i in range(5):
        name,x,y,ids=new_rows(i)
        d=packet(name)
        require(key(ids.tolist())==d["ids"],"different rows")
        systems[name]=dict(n=len(y)*64,metrics={t:metrics(np.array(a),y[:,64:,0]>0)for t,a in d["predictions"].items()})
    results={}
    outcomes={}
    for kind in KINDS:
        chunks=packet(kind)["chunks"]
        x,y,r=tasks(kind,pin["seeds"][kind])
        z=y[:,64:]>0
        ok=r[:,64:]>0
        k=np.arange(len(y))
        def join(field):return np.concatenate([np.asarray(row[field])for row in chunks])
        state=join("state")
        goal=join("intent")
        conf=join("reliability")
        correct=((goal>=.5)==ok).all(-1)
        stats=dict(n=len(y),feasible=int(ok.all(2).any(1).sum()),chance=float(ok.all(2).mean()),
                   bit=float(((state>=.5)==z).mean()),whole=float(((state>=.5)==z).all(2).mean()),
                   preference=float(((goal>=.5)==ok).mean()),confidence_mse=float(((conf-correct)**2).mean()),arms={})
        for method in chunks[0]["actions"]:
            pair=np.concatenate([np.asarray(row["actions"][method])for row in chunks])
            pick=pair[:,0].astype(int)
            solved=ok[k,pick].all(1)
            issued=pair[:,1]>=.8
            stats["arms"][method]=dict(success=int(solved.sum()),preserve=int(ok[k,pick,1].sum()),
                    issued=int(issued.sum()),wrong=int((issued&~solved).sum()),confidence=float(pair[:,1].mean()))
            outcomes[kind+"/"+method]=solved.astype(int).tolist()
        results[kind]=stats
        print(kind,{m:v["success"]for m,v in stats["arms"].items()},stats["arms"]["joint"])
    seal(T/"scores.json",dict(systems=systems,stats=results,ledger=outcomes,lock=sha(T/"lock.json")))
    print({t:round(float(np.mean([v["metrics"][t]["accuracy"]for v in systems.values()])),4)for t in systems[names[0]]["metrics"]})
if __name__=="__main__":
    torch.set_num_threads(2)
    if sys.argv[1]=="run":run()
    grade()
