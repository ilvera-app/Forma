"""Frozen compare of final actions. Choice is sealed before inspecting the candidate outcomes."""
from .concept_agent import *
from .concept_worlds import group
import secrets
T=DEST/"choice"
P=WEIGHTS/"choice"
KINDS=["spatial","circuit","carry","random"]
ARMS=["near","linear","kernel","forest","s0","s500","flat","net","direct","online","recent"]
def protocol():
    f=T/"trial.json"
    files={**sources(),**{k:sha(HOME/"discovery"/k)for k in ["concept_agent.py","concept_worlds.py","concept_trial.py"]}}
    if not f.exists():
        seal(f,dict(files=files,training=sha(DEST/"train3.json"),kinds=KINDS,arms=ARMS,
           primary="both requirements on one selected action, all episodes included",
           seeds={k:[secrets.randbits(48)for _ in range(96)]for k in KINDS},visible=32,options=32))
    p=read(f)
    require(p["files"]==files and p["training"]==sha(DEST/"train3.json"),"trial changed")
    return p

def propose(tag,x,y,r,q):
    if tag=="direct":
        intent=predict("net",x,r,q)
        state=None
        top=intent.prod(-1).argmax(-1)
    else:state,intent,top=decide(tag,x,y,q,y,r)
    return dict(pick=top.tolist(),intent=intent.round(5).tolist(),state=None if state is None else state.round(5).tolist())

def run():
    pin=protocol()
    adaptive={name:Learner(replay=name=="online") for name in ["recent","online"]}
    for kind in KINDS:
        x,y,r=group(kind,pin["seeds"][kind])
        visible=(x[:,:32],y[:,:32],r[:,:32],x[:,64:])
        for arm in ARMS:
            records=[]
            for j in range(0,len(x),12):
                a,b,c,d=[v[j:j+12]for v in visible]
                model=adaptive[arm].model if arm in adaptive else arm
                record=propose(model,a,b,c,d)
                records.append(record)
                if arm in adaptive:adaptive[arm].observe(a,b,steps=12)
            seal(P/kind/(arm+".json"),dict(records=records,trial=sha(T/"trial.json")))
        print("sealed",kind,flush=True)
    for name,l in adaptive.items():
        buf=io.BytesIO()
        torch.save(l.model.state_dict(),buf)
        atomic(P/(name+".pt"),buf.getvalue())

def grade():
    pin=protocol()
    files={f"{kind}/{arm}.json":sha(P/kind/(arm+".json"))for kind in KINDS for arm in ARMS}
    seal(T/"predictions.json",files)
    results={}
    outcomes={}
    for kind in KINDS:
        x,y,r=group(kind,pin["seeds"][kind])
        y=y[:,64:]>0
        ok=r[:,64:]>0
        k=np.arange(len(y))
        for arm in ARMS:
            path=f"{kind}/{arm}.json"
            packet=read(P/path)
            require(packet["trial"]==sha(T/"trial.json")and sha(P/path)==files[path],"predictions changed")
            def arr(tag):return np.concatenate([np.asarray(row[tag])for row in packet["records"]])
            choice=arr("pick")
            selected=ok[k,choice]
            solved=selected.all(1)
            p=arr("intent")
            confidence=p[k,choice].prod(1)
            t=dict(n=len(y),feasible=int(ok.all(2).any(1).sum()),solved=int(solved.sum()),
                     purpose=int(selected[:,0].sum()),preserved=int(selected[:,1].sum()),
                     intent_accuracy=float(((p>=.5)==ok).mean()),average_confidence=float(confidence.mean()),
                     accepted=int((confidence>=.8).sum()),incorrect_accepted=int(((confidence>=.8)&~solved).sum()),
                     chance=float(ok.all(2).mean()))
            if arm!="direct":
                s=arr("state")
                t.update(state_accuracy=float(((s>=.5)==y).mean()),all_bits=float(((s>=.5)==y).all(2).mean()))
            results[kind+"/"+arm]=t
            outcomes[kind+"/"+arm]=solved.astype(int).tolist()
        print(kind,[(a,results[kind+"/"+a]["solved"])for a in ARMS],flush=True)
    seal(T/"scores.json",dict(stats=results,outcomes=outcomes,lock=sha(T/"predictions.json")))
if __name__=="__main__":
    torch.set_num_threads(2)
    if sys.argv[1]=="run":run()
    grade()
