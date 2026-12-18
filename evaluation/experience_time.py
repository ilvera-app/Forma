"""Independent temporal diagnostics on real Python containers with simulated actions."""
from collections import deque
from .shared_world import bits
from discovery.experience_mind import ExperienceMind,fit
from discovery.recurrent_runtime import Recurrent,particles,torch
from discovery.recurrent_practice import D as ROOT,P as STATE0
from forma.paths import *
from concurrent.futures import ProcessPoolExecutor
import numpy as np,secrets,sys
D=ROOT/"final_time"
P=STATE0/"final_time"
KINDS=["deque","bytes","set","register"]
def design():
    path=D/"design.json"
    files={f:sha(HOME/f)for f in ["evaluation/experience_time.py","discovery/experience_mind.py","discovery/transition_memory.py","discovery/transition_train.py","state/recurrent-v1/experience/round-4.pt","discovery/recurrent_map.py","discovery/recurrent_runtime.py","discovery/order_search.py","state/recurrent-v1/active-4.pt"]}
    if not path.exists():
        seal(path,dict(files=files,jobs=[[k,secrets.randbits(51)]for k in KINDS for j in range(24)],
            criterion="Exact state after 1,2,4,8 events. Compare frozen, adaptive, first-round and uniform weights on new streams. 32 versus 128 demonstrated transitions. State feedback only during observation. No future truth between rollout steps."))
    p=read(path)
    require(p["files"]==files,"changed")
    return p

def system(kind,rng):
    order=rng.permutation(8)
    wires=rng.permutation(4)
    cmds=rng.permutation(4)
    def step(v):
        rows=[]
        for row in v:
            x=(row[order]>0).astype(int).tolist()
            a,b,c,d=(row[8+wires]>0).astype(int)
            op=cmds[a*2+b]
            if kind=="deque":
                obj=deque(x,maxlen=8)
                if op==0:obj.extend([c,d])
                elif op==1:obj.extendleft([c,d])
                elif op==2:obj.rotate(int(1+c+d))
                else:obj.reverse()
                result=list(obj)
            elif kind=="bytes":
                obj=bytearray(x)
                i=int(2*c+d)
                if op==0:obj[:4]=obj[4:]
                elif op==1:obj[i],obj[-i-1]=obj[-i-1],obj[i]
                elif op==2:obj[:]=obj[i:]+obj[:i]
                else:obj.reverse()
                result=list(obj)
            elif kind=="set":
                occupied=set(np.flatnonzero(x))
                delta={int(2*c+d),int(7-2*c-d)}
                if op==0:occupied.update(delta)
                elif op==1:occupied.difference_update(delta)
                elif op==2:occupied.symmetric_difference_update(delta)
                else:occupied.intersection_update(delta)
                result=[int(i in occupied)for i in range(8)]
            else:
                value=sum(v<<i for i,v in enumerate(x))
                num=int(c*2+d+1)
                value=[value+num,value-num,value^num,value<<num][op]%256
                result=[value>>i&1 for i in range(8)]
            rows.append(np.asarray(result)[np.argsort(order)]*2-1)
        return np.stack(rows)
    return step

def episode(k,s):
    rng=np.random.default_rng(s)
    step=system(k,rng)
    indices=rng.choice(4096,160,replace=False)
    obs=bits(indices[:128],12)*2-1
    first=bits(indices[128:],12)*2-1
    events=rng.choice([-1,1],(8,len(first),4))
    events[0]=first[:,8:]
    return (obs,step(obs),first[:,:8],events),step

def init():
    global agent
    torch.set_num_threads(1)
    agent=ExperienceMind()
def rollout(data,budget):
    obs,target,start,events=data
    x,z=obs[:budget],target[:budget]
    book=fit(x,z)
    current={name:start for name in ("frozen","adaptive","early","uniform","transition_only")}
    stored={k:[]for k in current}
    for t,commands in enumerate(events):
        # Shared observations and distinct predicted states. No execution callback.
        q=np.vstack([np.c_[current[name],commands]for name in current])
        arms,_=agent.effects(x[None],z[None],q[None],[book])
        values=np.concatenate([arms[name][0,i*len(start):(i+1)*len(start)]for i,name in enumerate(current)])
        _,_,states,_=particles(x,z,q,values,64)
        for name,value in zip(current,np.split(states,len(current))):
            current[name]=value
            stored[name].append(value.astype(int).tolist())
    return stored
def worker(pair):
    data,_=episode(*pair)
    return {str(n):rollout(data,n)for n in (32,128)}
def run(p):
    with ProcessPoolExecutor(4,initializer=init)as pool:
        if not (P/"predictions.json").exists():seal(P/"predictions.json",list(pool.map(worker,p["jobs"])))
    seal(D/"lock.json",dict(pin=sha(D/"design.json"),outputs=sha(P/"predictions.json")))
def grade(p):
    f=P/"predictions.json"
    require(read(D/"lock.json")==dict(pin=sha(D/"design.json"),outputs=sha(f)),"unlocked")
    ledger=[]
    for job,r in zip(p["jobs"],read(f),strict=True):
        (x,z,start,events),step=episode(*job)
        cur=start
        for t,commands in enumerate(events):
            cur=step(np.c_[cur,commands])
            if t+1 not in (1,2,4,8):continue
            correct=lambda a:int((np.asarray(a)==cur).all(1).sum())
            scores={b+"_"+a:correct(pred[t])for b,d in r.items()for a,pred in d.items()}
            scores["unchanged"]=correct(start)
            ledger.append(dict(group=job[0],horizon=t+1,scores=scores))
    totals={}
    for k in KINDS+["all"]:
        for t in (1,2,4,8):
            rows=[r["scores"]for r in ledger if r["horizon"]==t and k in ("all",r["group"])]
            totals[k+str(t)]=dict(n=len(rows)*32,**{a:sum(v[a]for v in rows)for a in rows[0]})
            if k=="all":print(t,totals[k+str(t)])
    seal(D/"scores.json",dict(ledger=ledger,totals=totals,lock=sha(D/"lock.json")))
if __name__=="__main__":
    p=design()
    if sys.argv[1]=="run":run(p)
    grade(p)
