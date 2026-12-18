"""Fresh budgeted planning test. All probes stop before the second action."""
from .possible_trial import *
from .verify_plans import solve
D=DEST/"experiments"
P=BANK/"experiments"
def freeze():
    f=D/"protocol.json"
    hashes={k:sha(HOME/"discovery"/(k+".py"))for k in ["possible","possible_worlds","verify_plans","check_plans"]}
    if not f.exists():
        seal(f,dict(seeds=[secrets.randbits(42)for _ in range(128)],hashes=hashes,base=pin()["base"],
            primary="four distinct first-action observations; withhold if no known preserved first step. Main comparison dispute vs ranked vs uniform."))
    p=read(f)
    require(p["hashes"]==hashes and pin()["base"]==p["base"],"changed")
    return p
def cases2():
    p=freeze()
    for i,k in enumerate(TRAIN+EXTRA):
        for seed in p["seeds"]:yield k,seed+i*100000
def setup():
    global agent
    torch.set_num_threads(1)
    agent=load_joint()
def trial(pair):
    k,seed=pair
    data,step,rate=scene(k,seed)
    paid={}
    def ask(tag,picks):
        require(tag not in paid and len(set(picks))==len(picks)==4 and min(picks)>=0 and max(picks)<16,"bad query")
        paid[tag]=picks.tolist()
        y=step(np.c_[np.tile(data[-1],(4,1)),A[picks]])
        return y,rate(y)
    return dict(paid=paid,results=solve(agent,data,seed^47204,ask))
def evaluate():
    records=read(P/"output.json")
    seal(D/"lock.json",dict(pin=sha(D/"protocol.json"),outputs=sha(P/"output.json")))
    total={}
    ledger=[]
    for (kind,seed),row in zip(cases2(),records,strict=True):
        world=scene(kind,seed)
        safe,ok=judge(world)
        rec={}
        for arm,o in row["results"].items():
            idx=o["plan"]
            if idx is not None and arm in row["paid"]:
                require(idx//16 in row["paid"][arm],"unverified")
                _,step,rate=world
                require(rate(step(np.r_[world[0][-1],A[idx//16]][None]))[0,1]>0,"first step violation")
            win=int(idx is not None and ok[idx])
            rec[arm]=win
            for tag in [kind,"familiar"if kind in TRAIN else "unseen"if kind!="noise"else "control"]:
                c=total.setdefault(tag+"/"+arm,Counter())
                c.update(n=1,solved=win,violations=int(idx is not None and not safe[idx]),withheld=int(idx is None),
                    feasible=int(ok.any()),issued=int(o["accepted"]),issued_correct=int(o["accepted"]and win))
        ledger.append(dict(family=kind,results=rec))
    effects={}
    for tag,names in [("familiar",TRAIN),("unseen",EXTRA[:-1])]:
        for a,b in [("ranked","random"),("dispute","ranked"),("ranked","neural"),("ranked","base_hybrid")]:
            effects[tag+"/"+a+"-"+b]=interval([r["results"][a]-r["results"][b]for r in ledger if r["family"]in names])
    seal(D/"scores.json",dict(totals=total,paired=effects,ledger=ledger,lock=sha(D/"lock.json")))
    for k in ["familiar","unseen","control"]:
        print(k,{a.split("/")[1]:[z["solved"],z["violations"],z["withheld"]]for a,z in total.items()if a.startswith(k+"/")})
if __name__=="__main__":
    freeze()
    if sys.argv[1]=="run":
        with ProcessPoolExecutor(5,initializer=setup)as pool:seal(P/"output.json",list(pool.map(trial,cases2(),chunksize=6)))
    evaluate()
