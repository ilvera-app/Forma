"""Independent differential checks on previously sealed repairs only.
No references or new outcomes are available to the learner."""
from evaluation.delta_human import *
from discovery.joint_guest import restricted
from evaluation.joint_bank import F as EARLIER
import json,random
NAMES=["scratch","stable","online","plain","previous"]
PROGRAM=r'''
import math,json,random,copy
def same(x,y):
    if type(x)==bool or type(y)==bool:return x is y
    if isinstance(x,(float,int))and isinstance(y,(float,int)):
        return x==y or math.isclose(x,y,abs_tol=TOL,rel_tol=1e-6)
    if type(x)!=type(y):return False
    if type(x)in (tuple,list):return len(x)==len(y)and all(same(a,b)for a,b in zip(x,y))
    return x==y
def invoke(s):
    g={}
    try:
        exec(s,g)
        return g[ENTRY]
    except BaseException:return None
def call(f,a):
    random.seed(128)
    return f(*copy.deepcopy(a))
ref=invoke(REF)
ans=[invoke(c)for c in PATCHES]
hits=[0]*len(ans)
n=0
for a in CASES:
    try:v=call(ref,a)
    except BaseException:continue
    n+=1
    for j,f in enumerate(ans):
        try:hits[j]+=int(same(v,call(f,a)))
        except BaseException:pass
print("CHECKED"+json.dumps([n,hits]))
'''
def work(job):
    warnings.simplefilter("ignore")
    row,score,old,idx=job
    i=row["i"]
    record=read(P/"external/judge.json")[idx]
    v=read(H/"public.json")[i]
    src,actions,new,_=setup(i,v)
    assert record["entry_point"]==v["entry_point"]
    opts=actions+new["options"]
    patches=[]
    tags={}
    for arm in NAMES:
        if arm=="previous":
            if not old["joint"]:continue
            hist=read(EARLIER/f"proposals/{old['t']}.json")
            ids=hist["answers"]["joint"]["chosen"]
        else:
            if not score[arm]["strict"]:continue
            ids=row[arm]["choice"]
        s=patch(src,[opts[j]for j in ids])
        if s not in patches:patches.append(s)
        tags[arm]=patches.index(s)
    if not tags:return dict(i=i,n=0,results={})
    public=read(H/"bank2"/f"{i}.json")["baseline"]
    used={x for group in public[1]for x in group} if public else set()
    examples=[a for a in record["plus_input"] if repr((tuple(a),{}))[:500]not in used and len(repr(a))<=2000 and all(isinstance(z,int)and abs(z)<=1000 for z in a)]
    random.Random(i+31972).shuffle(examples)
    examples=examples[:64]
    data=dict(ENTRY=record["entry_point"],TOL=record["atol"],REF=record["prompt"]+record["canonical_solution"],PATCHES=patches,CASES=examples)
    out=restricted("".join(k+"="+repr(z)+"\n"for k,z in data.items())+PROGRAM)
    try:n,hits=json.loads(out.split(b"CHECKED")[-1])
    except Exception:n,hits=0,[0]*len(patches)
    return dict(i=i,n=n,available=len(examples),results={k:hits[j]for k,j in tags.items()})
if __name__=="__main__":
    meta=read(D/"external.json")
    tests=read(P/"external/judge.json")
    require(key(tests)==meta["data"],"independent data")
    lookup={int(t["task_id"].split("/")[-1]):i for i,t in enumerate(tests)}
    history=read(HOME/"results/joint-v1/human/contracts.json")["rows"]
    old={r["i"]:dict(r,t=i)for i,r in enumerate(history)}
    preds=[]
    for j in range(2):
        f=F/f"pred{j}.json"
        lock=R/f"lock{j}.json"
        require(sha(lock)==meta["predictions"][j]and sha(f)==read(lock)["pred"],"changed")
        preds.extend(read(f))
    scores=read(R/"scores.json")["rows"]
    jobs=[(r,s,old[r["i"]],lookup[r["i"]])for r,s in zip(preds,scores,strict=True)]
    missing={r["i"]for r in read(R/"external.json")["rows"]if r["results"]and not r["n"]}
    with ProcessPoolExecutor(3)as pool:rows=list(pool.map(work,[item for item in jobs if item[0]["i"] in missing]))
    summary={}
    for a in NAMES:
        subset=[r for r in rows if a in r["results"]]
        summary[a]=dict(entered=len(subset),confirmed=sum(r["n"]>0 and r["results"][a]==r["n"]for r in subset),
                        unavailable=sum(r["n"]==0 for r in subset),checks=sum(r["n"]for r in subset))
    print(summary)
    seal(R/"bounded-retry.json",dict(summary=summary,rows=rows,program=sha(__file__)))
