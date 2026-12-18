"""Reuse the unchanged goal-only transfer worlds, with a sealed coding checkpoint."""
from .transfer_routes import cases,ARMS,BUDGET
from discovery.joint_session import Session
import torch
from discovery.joint_core import D,P
from forma.paths import *
from concurrent.futures import ProcessPoolExecutor
import sys
R=D/"routes"
F=P/"routes"
T=HOME/"results/process-v1/transfer"
arms=["precode","frozen","joint"]
def plan():
    p=read(T/"spec.json")
    files=[sha(q)for q in [__file__,HOME/"discovery/joint_session.py",HOME/"discovery/joint_core.py",
           HOME/"discovery/law_memory.py",HOME/"discovery/relation_memory.py",T/"spec.json",T/"scores.json",
           HOME/"evaluation/transfer_routes.py",D/"human/lock1.json",P/"model4.json"]]
    seal(R/"protocol.json",dict(files=files,arms=arms,primary="fixed original routes. Verify every edge. Compare to previously frozen results and frozen coding model."))
    return p
def work(task):
    i,job,half=task
    torch.set_num_threads(1)
    f=P/"human/proposals/163.json"
    require(sha(f)==read(D/"human/lock1.json")["head"],"coding model")
    after=read(f)["state"]["joint"]
    models={a:Session(F/str(i)/a,None if a=="precode"else after)for a in arms}
    for j,(cmd,obs,start,goal,table,_)in enumerate(cases(*job)):
        if j//5!=half:continue
        for a,model in models.items():
            if model.index>j:continue
            require(model.index==j,"sequence")
            model.route(i,cmd,start,goal,obs,lambda s,b:table[s,b],BUDGET,learn=a!="frozen")
    return [m.head for m in models.values()]
def run(p,h):
    with ProcessPoolExecutor(4)as pool:
        heads=list(pool.map(work,[(i,job,h)for i,job in enumerate(p["jobs"])]))
    seal(R/f"lock{h}.json",heads)
    print("sealed",h)
def grade(p):
    rows=[]
    previous=read(T/"scores.json")["rows"]
    for i,job in enumerate(p["jobs"]):
        for j,(_,obs,start,goal,table,opt)in enumerate(cases(*job)):
            r=dict(world=i,ep=j,opt=opt,prior=previous[10*i+j]["agent"]["ok"])
            for index,a in enumerate(arms):
                folder=F/str(i)/a
                f=folder/f"step-{j:06d}.json"
                data=read(f)
                if j:require(data["parent"]==sha(folder/f"step-{j-1:06d}.json"),"history")
                if j in (4,9):require(sha(f)==read(R/f"lock{j//5}.json")[i][index],"lock")
                seen={(s,b):t for s,b,t in obs}
                reach={start}
                out=data["result"]
                require(len(out["calls"])<=BUDGET,"cost")
                for u,b,v in out["calls"]:
                    while True:
                        n=len(reach)
                        reach.update(t for s,a0,t in obs if s in reach)
                        if len(reach)==n:break
                    require(u in reach and 0<=b<4 and (u,b)not in seen and table[u,b]==v,"query")
                    reach.add(v)
                    seen[u,b]=v
                r[a]=int(out["path"]is not None)
                if r[a]:
                    pos=start
                    for u,b,v in out["path"]:
                        require(pos==u and seen[u,b]==v and table[u,b]==v,"execution")
                        pos=v
                    require(pos==goal,"incomplete")
            rows.append(r)
    totals={}
    for n in [0,64,100]:
        sel=[r for r in rows if r["opt"]>=n]
        totals[str(n)]=dict(n=len(sel),**{a:sum(r[a]for r in sel)for a in arms+["prior"]})
    print(totals)
    seal(R/"scores.json",dict(totals=totals,rows=rows))
if __name__=="__main__":
    p=plan()
    if sys.argv[1]=="grade":grade(p)
    else:run(p,int(sys.argv[1]))
