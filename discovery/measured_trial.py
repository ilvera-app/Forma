"""Held-out software measurements. Random folds reuse rows within a system."""
from .concept_agent import *
from .measured_data import DIR,NAMES
import secrets
T=DEST/"software"
P=WEIGHTS/"software"
METHODS=["prior","near","linear","kernel","forest","s0","s500","flat","net"]
SIZES=[8,16,32,64]
def protocol():
    f=T/"trial.json"
    files={**sources(),**{k:sha(HOME/"discovery"/k)for k in ["concept_agent.py","measured_data.py","measured_trial.py"]}}
    if not f.exists():
        seal(f,dict(files=files,folds=24,seed=secrets.randbits(40),names=NAMES,sizes=SIZES,methods=METHODS,
               primary="accuracy and Brier at 32 labeled examples; systems equal weight. Query strategy compared at 32.",
               training=[sha(DEST/f"train{i}.json")for i in [0,3]],measurements=sha(DEST/"sources.json")))
    p=read(f)
    require(p["files"]==files and p["measurements"]==sha(DEST/"sources.json"),"trial changed")
    return p
def dataset(name):
    pin=protocol()
    file=DIR/(name+".csv")
    require(sha(file)==next(r["sha"]for r in read(DEST/"sources.json")if r["name"]==name),"data changed")
    data=np.loadtxt(file,skiprows=1,delimiter=",")
    x=data[:,:-1]
    require(len(np.unique(x,axis=0))==len(x) and set(x.flatten())=={0,1},"require distinct binary configurations")
    rng=np.random.default_rng(pin["seed"]+NAMES.index(name))
    ids=np.stack([rng.permutation(len(data))[:160]for _ in range(pin["folds"])])
    # Disjoint calibration rows define a binary performance target. Models see
    # only labels of queried rows. Raw performance is never an input.
    perf=data[ids,-1]
    cutoff=np.median(perf[:,:16],1,keepdims=True)
    y=(perf[:,16:]<=cutoff).astype(float)*2-1
    return x[ids[:,16:]]*2-1,y[:,:,None],ids

def active(tag,x,observe):
    k=np.arange(len(x))[:,None]
    ids=np.tile(np.arange(8),(len(x),1))
    for j in range(8):
        v=predict(tag,x[k,ids],observe(ids),x)[:,:,0]
        u=np.abs(v-.5)
        u[k,ids]=9
        ids=np.concatenate([ids,np.argsort(u,axis=1)[:,:3]],axis=1)
    return ids

def run(name):
    x,y,ids=dataset(name)
    pool=x[:,:80]
    query=x[:,80:]
    k=np.arange(len(x))[:,None]
    result={}
    for m in METHODS:
        for n in SIZES:
            p=predict(m,pool[:,:n],y[:,:n],query)
            result[f"{m}-{n}"]=p[:,:,0].tolist()
    selection={}
    for m in ["net","kernel"]:
        def ask(idx):
            require(int(idx.max())<80,"leak")
            return y[k,idx]
        use=active(m,pool,ask)
        require(all(len(set(r))==32 for r in use),"budget mismatch")
        selection[m]=use.tolist()
        result[m+"-active"]=predict(m,pool[k,use],ask(use),query)[:,:,0].tolist()
    # Test if useless evidence is mistaken for knowledge.
    wrong=np.random.default_rng(413).permutation(y[:,:32],axis=1)
    result["shuffled"]=predict("net",pool[:,:32],wrong,query)[:,:,0].tolist()
    seal(P/(name+".json"),dict(trial=sha(T/"trial.json"),ids=key(ids.tolist()),predictions=result,selected=selection))

def metrics(p,t):
    ok=(p>=.5)==t
    rank=np.argsort(np.abs(p-.5),axis=1)
    k=np.arange(len(t))[:,None]
    return dict(accuracy=float(ok.mean()),brier=float(((p-t)**2).mean()),
            confident_half=float(ok[k,rank[:,32:]].mean()),uncertain_half=float(ok[k,rank[:,:32]].mean()),
            good_choice=float(t[np.arange(len(t)),p.argmax(1)].mean()))
def grade():
    pin=protocol()
    lock={k:sha(P/(k+".json"))for k in NAMES}
    seal(T/"predictions.json",lock)
    out={}
    for name in NAMES:
        x,y,ids=dataset(name)
        f=P/(name+".json")
        d=read(f)
        require(sha(f)==lock[name]and key(ids.tolist())==d["ids"]and d["trial"]==sha(T/"trial.json"),"changed")
        out[name]={k:metrics(np.array(p),y[:,80:,0]>0)for k,p in d["predictions"].items()}
    avg={k:{m:float(np.mean([out[n][k][m]for n in NAMES]))for m in v}for k,v in out[NAMES[0]].items()}
    seal(T/"scores.json",dict(average=avg,systems=out,lock=sha(T/"predictions.json")))
    for k in METHODS:print(k,[round(avg[f"{k}-{n}"]["accuracy"],3)for n in SIZES])
    print(avg["net-active"],avg["net-32"])
if __name__=="__main__":
    torch.set_num_threads(2)
    if sys.argv[1]=="run":
        for name in NAMES:
            run(name)
            print(name,flush=True)
    grade()
