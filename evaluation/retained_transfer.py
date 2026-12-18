"""Replay HumanEvalPack with the original published split, no hidden feedback."""
from evaluation.delta_probes import H,B,catalogue
from discovery.structural_search import *
from discovery.joint_guest import test_many,passed
from evaluation.joint_type_audit import audit
from evaluation.joint_contract import consistent
from evaluation.joint_human import raw
from concurrent.futures import ProcessPoolExecutor
import time,sys,warnings,random
F=STATE/"inquest-v1/retained/human"
R=HOME/"results/inquest-v1/retained/human"
ARMS=["updated","roles","combined"]
def protocol():
    fs=[sha(p)for p in [__file__,HOME/"discovery/role_space.py",F.parent/"roles-2126.json",HOME/"discovery/structural_search.py",HOME/"discovery/consequence_space.py",
              HOME/"discovery/constrained_fit.py",HOME/"discovery/structural_growth.py",HOME/"results/structural-v1/restart/lock.json",D/"probes-lock.json",D/"plain.json",D/"stable.json",H/"public.json",H/"private.json",
              HOME/"evaluation/joint_type_audit.py",HOME/"evaluation/joint_contract.py"]]
    file=R/"protocol.json"
    if not file.exists():
        order=list(range(164))
        random.Random(3496).shuffle(order)
        seal(file,dict(files=fs,order=order,budget=40,arms=ARMS,
            gate="Compare roles and combined vs frozen updated. Same visible examples, all 164 count. One point is negligible. Raw, distinct failure and contract replay required."))
    p=read(file)
    require(p["files"]==fs,"changed")
    return p
def load(a):
    from discovery.constrained_fit import Constrained
    from discovery.structural_growth import restore
    from evaluation.delta_human import load as old
    if a=="scratch":return old("scratch")
    if a=="previous":return old("stable")
    if a=="initial":return restore(4)
    name="constrained"if a=="updated"else "free"
    path=STATE/"structural-v1/restart"
    f=path/f"{name}-5.npz"
    require(sha(f)==read(path/"pred.json")[name][-1]["sha"],"weights")
    return Constrained.restore(f)
def setup(i,v):
    bank=H/"bank2"/f"{i}.json"
    extra=B/f"{i}.json"
    require(sha(bank)==read(HOME/"results/joint-v1/human/public-lock.json")["bank"][i]and
            sha(extra)==read(D/"probes-lock.json")["hashes"][i],"public evidence changed")
    old=read(bank)
    new=read(extra)
    src,actions=catalogue(v)
    require(key(actions)==old["actions"],"catalogue")
    return src,actions,new,old

def run(p,half):
    public=read(H/"public.json")
    from discovery.role_space import Roles,vectors
    require(sha(F.parent/"roles-2126.json")==read(F.parent/"roles.json")[-1]["model"],"model")
    role=Roles.restore(read(F.parent/"roles-2126.json"))
    oldmodel=load("updated")
    class Policy:
        w=oldmodel.w
        def __init__(self,mode):self.mode=mode
        def rank(self,x):
            if self.mode=="updated":return oldmodel.rank(x)
            return role_scores*.10+(oldmodel.rank(x)if self.mode=="combined"else 0)
    models={a:Policy(a)for a in ARMS}
    logs=[]
    start=time.perf_counter()
    pending=[]
    for t in range(half*82,(half+1)*82):
        i=p["order"][t]
        v=public[i]
        src,actions,new,old=setup(i,v)
        opts=actions+new["options"]
        replies=old["answers"]+new["answers"]
        if old["answers"]:
            role_scores=role.score(list(vectors(src,(old["baseline"][0],new["visits"]),opts)))
        pairs={}
        row=dict(i=i)
        for arm,m in models.items():
            charged=set()
            def call(ids):
                token=tuple(sorted(ids))
                require(token not in charged and len(charged)<40,"budget")
                charged.add(token)
                if len(ids)==1:return replies[ids[0]]
                if token not in pairs:
                    r=test_many([patch(src,[opts[j]for j in ids])],v["example_test"],v["entry_point"])[0]
                    pairs[token]=None if not r else (r[0],r[2])
                return pairs[token]
            if old["answers"]:
                res,learned=solve(m,src,(old["baseline"][0],new["visits"]),opts,call)
                require(len(charged)==len(res["log"]),"missing charge")
            else:res=dict(choice=[],log=[])
            row[arm]=res
        logs.append(row)
    out=F/f"pred{half}.json"
    seal(out,logs)
    h=key(ARMS)
    seal(R/f"lock{half}.json",dict(protocol=key(p),sha=h,pred=sha(out)))
    print(half,len(logs),time.perf_counter()-start,flush=True)
def grade_one(row):
    warnings.simplefilter("ignore")
    i=row["i"]
    v=read(H/"public.json")[i]
    src,actions,new,old=setup(i,v)
    opts=actions+new["options"]
    hidden=read(H/"private.json")[i]
    solutions=[src]
    index={}
    for arm in ARMS:
        ids=row[arm]["choice"]
        s=patch(src,[opts[j]for j in ids])
        if s not in solutions:solutions.append(s)
        index[arm]=solutions.index(s)
    witnesses=None
    if len(solutions)>1:
        witnesses=audit(solutions,v["entry_point"],v["example_test"],hidden)
        pub=raw(solutions,v["example_test"],v["entry_point"])
        priv=raw(solutions,hidden,v["entry_point"])
    out=dict(i=i)
    for arm,j in index.items():
        valid=False
        complete=False
        if j and witnesses:
            complete=bool(pub[j]and priv[j]and all(map(passed,witnesses[j])))
            known={x for u in [witnesses[j][0],witnesses[0][0]]for group in u[1]for x in group}
            original=witnesses[0][1]
            newfailure=any(not ok and calls and set(calls).isdisjoint(known)for ok,calls in zip(original[0],original[1]))
            same=not consistent(src,v["entry_point"])or consistent(solutions[j],v["entry_point"])
            valid=bool(complete and priv[0]is False and newfailure and same)
        n=len(row[arm]["log"])
        ids=row[arm]["choice"]
        out[arm]=dict(probes=n,first=int(valid and n==1),five=int(valid and n<=5),strict=int(valid),
             public=int(bool(j)),full=int(complete),combined=int(valid and len(ids)>1),
             induced=int(valid and any(opts[k]["op"]=="induced"for k in ids)),
             extra=int(valid and any(k>=len(actions)for k in ids)),unknown=int(bool(j and (not witnesses or priv[j]is None or pub[j]is None))))
    return out
def grade(p):
    rows=[]
    for part in range(2):
        f=F/f"pred{part}.json"
        require(read(R/f"lock{part}.json")==dict(protocol=key(p),sha=key(ARMS),pred=sha(f)),"lock")
        rows.extend(read(f))
    require([r["i"]for r in rows]==p["order"],"order")
    with ProcessPoolExecutor(4)as pool:results=list(pool.map(grade_one,rows))
    totals={}
    old={r["i"]:r["joint"]for r in read(HOME/"results/joint-v1/human/contracts.json")["rows"]}
    for a in ARMS:
        totals[a]={k:sum(r[a][k]for r in results)for k in results[0][a]}
        print(a,totals[a])
    intervals={}
    for a in ARMS+["reference"]:
        diff=np.array([r["combined"]["strict"]-(old[r["i"]]if a=="reference"else r[a]["strict"])for r in results])
        intervals[a]=dict(wins=int(sum(diff>0)),losses=int(sum(diff<0)),ci=np.quantile(
            np.random.default_rng(744).choice(diff,(10000,len(diff))).mean(1),[.025,.975]).tolist())
    seal(R/"scores.json",dict(totals=totals,rows=results,intervals=intervals))
if __name__=="__main__":
    warnings.simplefilter("ignore")
    p=protocol()
    if sys.argv[1]=="grade":grade(p)
    else:run(p,int(sys.argv[1]))
