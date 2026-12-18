"""Frozen planner audit with memory controls, depth search and unseen topologies."""
from .journeys import cases,BUDGET
from discovery.frontier import explore,memory
from discovery.path_value import *
import sys
R=D/"audit"
F=P/"audit"
arms=["depth","breadth","cold","frozen","no_value","agent"]
def design():
    hashes=[sha(p)for p in [__file__,HOME/"evaluation/journeys.py",HOME/"discovery/frontier.py",D/"frontier/4.json",D/"path-training.json",D/"training.json"]]
    if not (R/"spec.json").exists():
        seal(R/"spec.json",dict(files=hashes,arms=arms,jobs=[[k,secrets.randbits(51)]for k in ["local","hidden","mixed","fork","tree","maze","portals","cycles"]for _ in range(16)]))
    p=read(R/"spec.json")
    require(p["files"]==hashes,"changed")
    return p
def other(kind,seed):
    rng=np.random.default_rng(seed)
    cmd=rng.choice(16,4,replace=False)
    label=rng.permutation(256)
    graph=[set()for _ in label]
    def link(i,j):
        graph[i].add(j)
        graph[j].add(i)
    if kind=="tree":
        for i in range(1,256):link(i,(i-1)//2)
    if kind=="maze":
        stack=[0]
        seen={0}
        while stack:
            i=stack[-1]
            choices=[j for j in (i-16,i+16,i-1,i+1) if 0<=j<256 and abs(i%16-j%16)<=1 and j not in seen]
            if choices:
                j=int(rng.choice(choices))
                link(i,j)
                stack.append(j)
                seen.add(j)
            else:stack.pop()
    if kind in ["portals","cycles"]:
        for i in range(256):
            link(i,(i+1)%256)
            if kind=="portals" and i%8==0:link(i,int(rng.integers(256)))
            if kind=="cycles" and i%16==0:link(i,i+15)
    table=np.empty((256,4),int)
    for i,adj in enumerate(graph):
        a=sorted(adj)[:4]
        table[label[i]]=rng.permutation(label[a+[i]*(4-len(a))])
    idx=rng.choice(1024,32,replace=False)
    for j in range(10):
        if j==5:
            for i in rng.choice(256,64,replace=False):table[i]=rng.permutation(table[i])
        obs=np.c_[idx//4,idx%4,table.ravel()[idx]].tolist()
        s=int(label[rng.integers(16)])
        q=[s]
        d={s:0}
        for v in q:
            for t in table[v]:
                if int(t)not in d:
                    q.append(int(t))
                    d[int(t)]=d[v]+1
        g=int(rng.choice(q[len(q)//3:]))
        yield cmd,obs,s,g,table,d[g]

def run(p):
    net=restore()
    value=load_policy()
    model=read(D/"frontier/4.json")["weights"]
    ledger=[]
    for i,job in enumerate(p["jobs"]):
        books={a:memory()for a in arms}
        generator=cases if i<64 else other
        for j,(cmd,obs,start,goal,table,opt)in enumerate(generator(*job)):
            if j%5==0:mu=compile_model(net,cmd,obs)
            v=value.priorities(mu,goal)
            row=dict(family=job[0],world=i,episode=j,opt=opt)
            for a in arms:
                w=dict(depth=[0,1,0,0,0,1,0,0],breadth=[0,-1,0,0,0,1,0,0]).get(a,model)
                o,after=explore(start,goal,4,obs,books[a],lambda s,b:table[s,b],BUDGET,
                              v if a!="no_value"else np.zeros_like(v),w)
                if a in ("no_value","agent")or(a=="frozen"and j==0):books[a]=after
                row[a]=o
            ledger.append(row)
    seal(F/"out.json",ledger)
    seal(R/"lock.json",dict(outputs=sha(F/"out.json"),protocol=key(p)))
def grade(p):
    require(read(R/"lock.json")==dict(outputs=sha(F/"out.json"),protocol=key(p)),"locked")
    ledger=read(F/"out.json")
    require(len(ledger)==len(p["jobs"])*10,"missing")
    rows=[]
    for i,job in enumerate(p["jobs"]):
        for j,(_,obs,start,goal,table,opt)in enumerate((cases if i<64 else other)(*job)):
            out=ledger[i*10+j]
            r=dict(world=i,family=job[0],ep=j,opt=opt)
            for a in arms:
                o=out[a]
                seen={(s,b):t for s,b,t in obs}
                reachable={start}
                require(len(o["calls"])<=BUDGET,"cost")
                for u,b,v in o["calls"]:
                    while True:
                        n=len(reachable)
                        reachable.update(t for x,y,t in obs if x in reachable)
                        if len(reachable)==n:break
                    require(u in reachable and 0<=b<4 and table[u,b]==v and (u,b)not in seen,"bad query")
                    seen[u,b]=v
                    reachable.add(v)
                r[a]=int(o["path"]is not None)
                if r[a]:
                    pos=start
                    for u,b,v in o["path"]:
                        require(pos==u and seen[u,b]==v and table[u,b]==v,"invalid route")
                        pos=v
                    require(pos==goal,"wrong goal")
            rows.append(r)
    totals={}
    for name,pred in dict(same=lambda r:r["world"]<64,unseen=lambda r:r["world"]>=64,
        long=lambda r:r["opt"]>=64,extreme=lambda r:r["opt"]>=100,
        **{k:lambda r,k=k:r["family"]==k for k in sorted(set(r["family"]for r in rows))}).items():
        rr=[r for r in rows if pred(r)]
        totals[name]=dict(n=len(rr),**{a:sum(r[a]for r in rr)for a in arms})
        print(name,totals[name])
    seal(R/"scores.json",dict(rows=rows,totals=totals))
if __name__=="__main__":
    torch.set_num_threads(1)
    p=design()
    if sys.argv[1]=="run":run(p)
    else:grade(p)
