"""Measured software. Five new systems, no configuration reused between episodes within a system."""
from .concept_agent import *
from .concept_policy import restore,p
from .measured_data import DIR
from .measured_trial import metrics
import secrets
T=DEST/"transfer"
P=WEIGHTS/"transfer"
def design():
    f=T/"trial.json"
    files={**sources(),**{k:sha(HOME/"discovery"/k)for k in ["concept_cache.py","cache_fit.py","concept_policy.py","concept_transfer.py","concept_agent.py","measured_trial.py"]}}
    if not f.exists():
        seal(f,dict(files=files,training=sha(DEST/"fast.json"),seed=secrets.randbits(40),data=sha(DEST/"transfer-data.json"),
          primary="binary measurement threshold from 32 calibration rows; 12 non-overlapping episodes per system; 32 new observations; 64 locked tests",
          memory="at most 64 earlier paid observations from the same system. Frozen bank uses first 2 episodes. Same policy on all five."))
    pin=read(f)
    require(pin["files"]==files and pin["data"]==sha(DEST/"transfer-data.json"),"trial changed")
    return pin
def sample_data(index):
    pin=design()
    item=read(DEST/"transfer-data.json")[index]
    file=DIR/(item["name"]+".csv")
    require(sha(file)==item["sha"],"changed data")
    allrows=np.loadtxt(file,skiprows=1,delimiter=",")
    x=allrows[:,:-1]
    require(np.isfinite(allrows).all(),"non-finite sample")
    _,ix,count=np.unique(x,axis=0,return_index=True,return_counts=True)
    ids=np.random.default_rng(pin["seed"]+index).permutation(ix[count==1])
    require(len(ids)>=1952,"too few distinct inputs")
    threshold=np.median(allrows[ids[:32],-1])
    ids=ids[32:1952].reshape(12,160)
    raw=x[ids]
    # The known, unlabeled design space supplies ranks. No test performance
    # or column names are used to map numeric options into [-1,1].
    encoded=np.zeros_like(raw)
    for j in range(raw.shape[-1]):
        levels=np.unique(raw[:,:,j])
        if len(levels)>1:encoded[:,:,j]=np.searchsorted(levels,raw[:,:,j])*2/(len(levels)-1)-1
    return item["name"],encoded,(allrows[ids,-1:]<=threshold).astype(float)*2-1,ids

@torch.inference_mode()
def run():
    model=restore()
    for i in range(5):
        name,x,y,ids=sample_data(i)
        q=x[:,96:]
        result={}
        selections=[]
        for method in ["linear","kernel","forest","fast","net","near"]:
            def score(a,b,c):
                if method=="fast":return p(model,a,b,c)[:,:,0]
                return predict(method,a,b,c)[:,:,0]
            result[method]=score(x[:,:32],y[:,:32],q).tolist()
            if method in ("fast","forest","kernel"):
                for mode in ["online","frozen"]:
                    out=[]
                    for j in range(len(x)):
                        start=0 if mode=="frozen"else max(0,j-2)
                        stop=min(j,start+2)
                        rows=list(range(start,stop))+[j]
                        a=x[rows,:32].reshape(1,-1,x.shape[-1])
                        b=y[rows,:32].reshape(1,-1,1)
                        out.extend(score(a,b,q[j:j+1]).tolist())
                    result[method+"-"+mode]=out
            if method in ("fast","kernel"):
                sel=np.tile(np.arange(8),(12,1))
                k=np.arange(12)[:,None]
                for _ in range(8):
                    prob=score(x[k,sel],y[k,sel],x[:,:96])
                    gap=np.abs(prob-.5)
                    gap[k,sel]=9
                    sel=np.concatenate([sel,np.argsort(gap,axis=1)[:,:3]],1)
                require(sel.max()<96 and all(len(set(s))==32 for s in sel),"active leak")
                result[method+"-active"]=score(x[k,sel],y[k,sel],q).tolist()
                selections.append(sel.tolist())
        seal(P/f"{i}.json",dict(name=name,ids=key(ids.tolist()),predictions=result,selected=selections,pin=sha(T/"trial.json")))
        print(name,flush=True)

def grade():
    pin=design()
    lock=[sha(P/f"{i}.json")for i in range(5)]
    seal(T/"lock.json",lock)
    out={}
    for i in range(5):
        name,x,y,ids=sample_data(i)
        f=P/f"{i}.json"
        d=read(f)
        require(sha(f)==lock[i]and key(ids.tolist())==d["ids"]and d["pin"]==sha(T/"trial.json"),"changed")
        out[name]={k:metrics(np.array(v),y[:,96:,0]>0)for k,v in d["predictions"].items()}
    avg={k:{m:float(np.mean([s[k][m]for s in out.values()]))for m in v}for k,v in next(iter(out.values())).items()}
    seal(T/"scores.json",dict(average=avg,systems=out,lock=sha(T/"lock.json")))
    print({k:round(v["accuracy"],4)for k,v in avg.items()})
if __name__=="__main__":
    torch.set_num_threads(2)
    if sys.argv[1]=="run":run()
    grade()
