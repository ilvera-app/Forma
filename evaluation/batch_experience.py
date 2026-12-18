"""Additional simulator access only, never V1. Uniform and fixed local interventions."""
from evaluation.extra_sensors import owner,case,DOMAINS
from evaluation.terminal_general import weights,Metric,encode
from discovery.neighbor_runtime import experiments,fast,Neighborhood,torch,ids
from forma.paths import *
import numpy as np,time,sys,secrets
D=HOME/"results/experience"
P=STATE/"experience"

def plan():
    f=D/"batch-design.json"
    hashes=[sha(p)for p in [__file__,HOME/"discovery/neighbor_runtime.py",HOME/"discovery/fast_experience.py",
         HOME/"evaluation/extra_sensors.py",HOME/"evaluation/shared_world.py",D/"nearby.json"]]
    if not f.exists():
        seal(f,dict(files=hashes,jobs=[[k,secrets.randbits(51)+(1<<58)]for k in DOMAINS for _ in range(256)],
          goal="Additional unjudged readings. Fixed 96 and 512 local interventions vs random, original 32 judgments only."))
    s=read(f)
    require(hashes==s["files"],"version")
    return s
def restore():
    m=Neighborhood()
    require(sha(P/"nearby.pt")==read(D/"nearby.json")["sha"],"weights")
    m.load_state_dict(torch.load(P/"nearby.pt",map_location="cpu",weights_only=True))
    return m.eval()
def inputs(group):
    contexts=[owner(*job)for job in group]
    original=list(map(np.stack,zip(*(v for v,fn in contexts))))
    bundles={}
    costs={}
    for random in [True,False]:
        st=time.perf_counter()
        proposals=[experiments(v[0],v[3],512,random)for v,fn in contexts]
        t=time.perf_counter()
        effects=[fn(a)for (v,fn),a in zip(contexts,proposals)]
        end=time.perf_counter()
        costs[str(random)]=[t-st,end-t]
        bundles[random]=(np.stack(proposals),np.stack(effects))
    return original,bundles,costs
@torch.inference_mode()
def run(s):
    torch.set_num_threads(2)
    net=restore()
    goal=weights("metric",3000,Metric)
    answers={}
    clock=[]
    total=time.perf_counter()
    for i in range(0,len(s["jobs"]),24):
        (x,z,r,q),extra,cost=inputs(s["jobs"][i:i+24])
        tz,tr,tq=[torch.tensor(t,dtype=torch.float32)for t in (z,r,q)]
        def record(tag,v):
            score=goal.predict(tz,tr,tr,torch.tanh(v*.5)).sigmoid().prod(2)
            answers.setdefault(tag,[]).extend(encode(int(j),a.numpy())for j,a in zip(score.argmax(1),v))
        def standard(tag,X,Y):
            xx,yy=[torch.tensor(v,dtype=torch.float32)for v in [X,Y]]
            record(tag,goal.predict(xx,yy,yy,tq))
        standard("base",x,z)
        for random in (True,False):
            a,h=extra[random]
            for k in (96,512):
                X,Y=np.concatenate([x,a[:,:k]],1),np.concatenate([z,h[:,:k]],1)
                require(not(ids(X)[:,:,None]==ids(q)[:,None,:]).any(),"query leaked")
                standard(("uniform"if random else "focused")+str(k),X,Y)
                if not random:
                    t=time.perf_counter()
                    v=fast(net,X,Y,q)
                    record("neural"+str(k),v)
                    cost["neural"+str(k)]=time.perf_counter()-t
        clock.append(cost)
    seal(D/"batch-lock.json",dict(version=key(s),answers=seal(P/"batch-pred.json",answers)))
    save(D/"batch-time.json",dict(seconds=time.perf_counter()-total,acquisition_512=np.sum([r["False"]for r in clock],0).tolist(),
        inference_512=sum(r["neural512"]for r in clock),inference_96=sum(r["neural96"]for r in clock)))
def grade(s):
    require(read(D/"batch-lock.json")==dict(version=key(s),answers=sha(P/"batch-pred.json")),"lock")
    report={}
    truth=[case(*j)[1]for j in s["jobs"]]
    for name,rows in read(P/"batch-pred.json").items():
        ok=[int(r[j].all())for (j,_),(z,r)in zip(rows,truth,strict=True)]
        exact=float(np.mean([np.equal(pred,encode(0,z)[1])for (_,pred),(z,r)in zip(rows,truth)]))
        report[name]=dict(total=sum(ok),exact=exact,domains={k:sum(t for t,(w,_)in zip(ok,s["jobs"])if w==k)for k in DOMAINS})
        print(name,sum(ok),exact)
    seal(D/"batch.json",report)
if __name__=="__main__":
    s=plan()
    if sys.argv[1]=="run":run(s)
    grade(s)
