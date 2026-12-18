"""Promotion based on genuinely new trials including shift. No trial outcome in memory."""
from .possible_trial import *
from .orbits import Library,extract,plans
D=DEST/"library"
P=BANK/"library"
def design():
    f=D/"protocol.json"
    files={s:sha(HOME/"discovery"/(s+".py"))for s in ["possible","orbits","orbit_trial","possible_worlds","possible_trial"]}
    if not f.exists():
        seal(f,dict(parent=sha(DEST/"trial.json"),files=files,origin=sha(BANK/"experience.json"),
            seeds={s:[secrets.randbits(42)for _ in range(n)]for s,n in [("gate",112),("test",176)]},
            criterion="18 observed transitions. Permanent prior needs lower paired bound above zero vs both unchanged and flat, no increase in total violations and no decrease on shifted tasks."))
    p=read(f)
    require(p["files"]==files and p["parent"]==sha(DEST/"trial.json")and p["origin"]==sha(BANK/"experience.json"),"changed")
    return p

def extract_all():
    counts=Counter()
    for pair in cases("experience"):
        x,y,r,_=scene(*pair)[0]
        extract(counts,x,y);extract(counts,y,r)
    seal(P/"student.json",counts)
    print("discovered",counts,flush=True)

def setup():
    global M,libs
    torch.set_num_threads(1)
    M=load_joint()
    data=read(P/"student.json")
    libs={"uniform":Library({},True),"learned":Library(data)}
def cases_new(stage):
    p=design()
    for k,kind in enumerate(TRAIN+EXTRA):
        for seed in p["seeds"][stage]:yield kind,seed+k*500000
def solve(pair):
    (x,y,r,start),_,_=scene(*pair)
    return plans(M,(x[:18],y[:18],r[:18],start),A,pair[1]^28391,libs)
def evaluate(stage):
    f=P/(stage+".json")
    seal(D/(stage+"-lock.json"),dict(hash=sha(f),candidate=sha(P/"student.json"),protocol=sha(D/"protocol.json")))
    total={}
    ledger=[]
    for pair,row in zip(cases_new(stage),read(f),strict=True):
        kind=pair[0]
        safe,ok=judge(scene(*pair))
        record={}
        for arm,(index,slots,goals)in row.items():
            record[arm]=int(ok[index])
            for group in [kind,"familiar"if kind in TRAIN else "unseen"if kind!="noise"else "control","structured"if kind!="noise"else "random"]:
                t=total.setdefault(group+"/"+arm,Counter())
                t.update(n=1,solved=int(ok[index]),preserved=int(safe[index]),roles=slots,judgments=goals,feasible=int(ok.any()))
        ledger.append(dict(family=kind,scores=record))
    comparisons={b:interval([r["scores"]["learned"]-r["scores"][b]for r in ledger if r["family"]!="noise"])for b in ("unchanged","uniform")}
    seal(D/(stage+".json"),dict(totals=total,paired=comparisons,ledger=ledger,lock=sha(D/(stage+"-lock.json"))))
    if stage=="gate":
        passed=all(v["ci"][0]>0 for v in comparisons.values())and all(
                total["structured/learned"]["preserved"]>=total["structured/"+b]["preserved"]and
                total["unseen/learned"]["solved"]>=total["unseen/"+b]["solved"]for b in comparisons)
        seal(D/"promotion.json",dict(promote=passed,gate=sha(D/"gate.json"),candidate=sha(P/"student.json")))
    for kind in ["structured","familiar","unseen","control"]:
        print(stage,kind,[(k,v["solved"],v["preserved"])for k,v in total.items()if k.startswith(kind+"/")],flush=True)

if __name__=="__main__":
    design()
    extract_all()
    with ProcessPoolExecutor(5,initializer=setup)as pool:
        for stage in ["gate","test"]:
            path=P/(stage+".json")
            if not path.exists():seal(path,list(pool.map(solve,cases_new(stage),chunksize=8)))
            evaluate(stage)
