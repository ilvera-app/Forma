"""Learning from self-collected evidence alone. Unannounced structural changes in a live sequence."""
from .core_trial import *
from .mind import Mind
from .device import machine,layout,tests,assess

DEST=OUT/"lifetime"
ARCHIVE=CACHE/"lifetime"
def freeze_online():
    f=DEST/"protocol.json"
    files={s:sha(HOME/"discovery"/(s+".py"))for s in ["reason","revision","intent_probe","challenge","device","lifetime","mind","core_trial"]}
    if not f.exists():
        seal(f,dict(seeds=[secrets.randbits(52)for _ in range(32)],files=files,
           arms=["online","cold","frozen"],shifts={"3":"replace three roles","5":"replace layout"},
           measure="cumulative paid probes and valid goals over 8 episodes, no archive"))
    pin=read(f)
    require(pin["files"]==files,"changed")
    return pin

def sequence(seed):
    r=random.Random(seed)
    k=r.choice([3,4])
    w=layout(r,k)
    seen=set()
    for j in range(8):
        if j==3:
            for i in r.sample(range(12),3):w[i]=r.sample(range(12),k)
        if j==5:w=layout(r,k)
        m=machine(r,w,seen,"shared")
        goals,opt=tests(r,m,8)
        pool=r.sample(sorted(set(range(4096))-{g[0]for g in goals}),1400)
        examples=[(r.randrange(4096)&~(mask|guard))|want|(start&guard)for start,mask,want,guard,*_ in goals]
        yield j,m,goals,opt,pool,examples

def feedback(g,log):
    start,mask,want,guard,prefer,desired,cost=g
    def rate(middle,end):
        log.append([middle,end])
        if ((middle^start)|(end^start))&guard or (end&mask)!=want:return None
        return -2*((end^desired)&prefer).bit_count()
    return rate

def run(i):
    pin=freeze_online()
    memory={arm:{}for arm in pin["arms"]}
    data=[]
    for j,m,goals,opt,pool,examples in sequence(pin["seeds"][i]):
        for arm in pin["arms"]:
            mind=Mind.restore(memory[arm])
            probes=[]
            ratings=[]
            def query(a,x):
                probes.append((a,x))
                return int(m[a,x])
            requests=[(g[0],x,g[-1],feedback(g,ratings))for g,x in zip(goals,examples)]
            reply=mind.episode(pool,query,requests,184223*i+j,learn=arm=="online"or (arm=="frozen"and j==0))
            require(len(probes)==reply["probes"]<=96 and len(ratings)==sum(reply["questions"]),"budget")
            memory[arm]=json.loads(canonical(reply["memory"]))
            data.append(dict(j=j,arm=arm,reply=reply,probes=probes,ratings=len(ratings),inputs=key([pool,goals,examples])))
    seal(ARCHIVE/f"{i:03}.json",dict(pin=sha(DEST/"protocol.json"),data=data))

def grade():
    pin=freeze_online()
    hashes=[sha(ARCHIVE/f"{i:03}.json")for i in range(len(pin["seeds"]))]
    seal(DEST/"lock.json",hashes)
    totals=defaultdict(Counter)
    ledger=[]
    for i,seed in enumerate(pin["seeds"]):
        f=ARCHIVE/f"{i:03}.json"
        r=read(f)
        require(sha(f)==hashes[i]and r["pin"]==sha(DEST/"protocol.json"),"trial changed")
        seq=list(sequence(seed))
        for row in r["data"]:
            j,m,goals,opt,pool,examples=seq[row["j"]]
            arm=row["arm"]
            v=row["reply"]
            require(row["inputs"]==key([pool,goals,examples]) and all(x in pool for a,x in row["probes"]),"evidence")
            c=Counter(n=1,calls=v["probes"],ratings=row["ratings"],retained=int(bool(v["memory"])))
            for z in assess(m,goals,opt,v["plans"]):c.update(z)
            for a,g in zip(v["intents"],goals):
                x,m0,w,b,p,d,cost=g
                _,u,v0,t,s,q,_=a
                c["equivalent"]+=int(t==b and (u|b)==(m0|b)and not((w^v0)&~b)and not((s^p)&~b)and not((q^d)&~b))
            totals[f"{arm}/{j}"].update(c)
            totals[arm].update(c)
            ledger.append(dict(index=i,j=j,arm=arm,stats=c))
    seal(DEST/"results.json",dict(totals=totals,ledger=ledger,lock=sha(DEST/"lock.json")))
    for arm in pin["arms"]:
        print(arm,totals[arm],[(round(totals[f"{arm}/{j}"]["calls"]/len(hashes),1),totals[f"{arm}/{j}"]["solved"])for j in range(8)])

if __name__=="__main__":
    freeze_online()
    if sys.argv[1]=="run":
        with ProcessPoolExecutor(6)as pool:list(pool.map(run,range(32)))
    grade()
