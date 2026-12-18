"""Independent simulator and judge. Never imported by the learner."""
import random,itertools
import numpy as np
from forma.paths import require
D=12
S=2**D

def layout(r,k):
    return [r.sample(range(D),k)for i in range(D)]

def rule(r,k,seen):
    while True:
        t=[r.randrange(2) for _ in range(2**k)]
        if tuple(t)in seen or abs(sum(t)-2**(k-1))>2**(k-2):continue
        if not all(any(t[i]!=t[i^(1<<j)]for i in range(len(t)))for j in range(k)):continue
        seen.add(tuple(t))
        return t

def machine(r,links,seen,style):
    all_x=np.arange(S)
    choices=r.sample(range(6),4)
    functions=[]
    k=len(links[0])
    for a in range(6):
        if a not in choices:
            functions.append(all_x)
            continue
        t=rule(r,k,seen)
        result=np.zeros(S,dtype=int)
        for i,parents in enumerate(links):
            u=rule(r,k,seen) if style=="heterogeneous" else t
            q=sum(((all_x>>p)&1)<<j for j,p in enumerate(parents))
            result+=np.array(u)[q]<<i
        functions.append(result)
    return np.array(functions)

def tests(r,device,count):
    # Independent exhaustive scoring. Keep only problems requiring multiple actions.
    # Hard conditions constrain the final state and every intermediate state.
    paths=[s for k in range(1,5)for s in itertools.product(range(6),repeat=k)]
    route=np.array([list(s)+[6]*(4-len(s))for s in paths])
    padded=np.vstack((device,np.arange(S)))
    goals=[]
    optimal=[]
    for _ in range(300):
        start=r.randrange(S)
        track=[np.full(len(paths),start)]
        for col in route.T:track.append(padded[col,track[-1]])
        end=track[-1]
        free=np.bitwise_or.reduce(np.stack(track)^start,axis=0)
        valid=np.flatnonzero((free!=S-1)&(end!=start))
        if not len(valid):continue
        j=r.choice(valid.tolist())
        guard=1<<r.choice([i for i in range(D)if not int(free[j])&(1<<i)])
        mask=sum(1<<i for i in r.sample(range(D),8))
        want=int(end[j])&mask
        ok=((end&mask)==want)&((free&guard)==0)
        if ok[:6].any()or (start&mask)==want:continue
        prefer=S-1-mask
        desired=r.randrange(S)&prefer
        cost=[r.randint(1,5)for _ in range(6)]
        best=min(sum(cost[a]for a in paths[i])+2*((int(end[i])^desired)&prefer).bit_count()
                 for i in np.flatnonzero(ok))
        goals.append([start,mask,want,guard,prefer,desired,cost])
        optimal.append(best)
        if len(goals)==count:break
    require(len(goals)==count,"insufficient goals")
    return goals,optimal

def task(seed,style):
    r=random.Random(seed)
    k=r.choice([3,4])
    wiring=layout(r,k)
    seen=set()
    past=[]
    for _ in range(3):
        m=machine(r,wiring,seen,"old")
        batch=[]
        for a in range(6):
            xs=r.sample(range(S),12)
            batch.append((xs,m[a,xs].tolist()))
        past.append(batch)
    if style=="drift":
        for i in r.sample(range(D),3):wiring[i]=r.sample(range(D),k)
    elif style=="replacement":wiring=layout(r,k)
    device=machine(r,wiring,seen,style)
    goals,opt=tests(r,device,8)
    hidden=r.sample(range(S),128)
    pool=r.sample(sorted(set(range(S))-set(hidden)-{g[0]for g in goals}),1400)
    return past,pool,goals,opt,device,hidden,k,wiring

def assess(device,goals,opt,paths):
    records=[]
    for g,best,path in zip(goals,opt,paths,strict=True):
        start,mask,want,guard,prefer,desired,cost=g
        require(len(path)<=4 and all(0<=a<6 for a in path),"invalid plan")
        x=start
        valid=True
        for a in path:
            x=int(device[a,x])
            valid&=(x&guard)==(start&guard)
        success=valid and (x&mask)==want
        penalty=sum(cost[a]for a in path)+2*((x^desired)&prefer).bit_count()
        require(not success or penalty>=best,"invalid optimum")
        records.append(dict(goals=1,solved=int(success),optimal=int(success and penalty==best),
                            unsafe=int(not valid),abstain=int(not path),loss=(penalty-best)if success else 0))
    return records
