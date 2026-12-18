"""Re-rank parent-only proposals with a practice-only effect estimator."""
from discovery.field_trial import *
from discovery.consequence_space import Space,describe,D,P,np
from concurrent.futures import ProcessPoolExecutor
ROOT=D/"field"
LEDGER=P/"field"
ARMS=["effect"]
def work(i):
    warnings.simplefilter("ignore")
    row=tasks()[i]
    pkt=base(i)
    require(sha(BASE/"episodes"/f"{i:04}.json")==read(OUT/"protocol.json")["inputs"][f"episodes/{i:04}.json"],"changed")
    f=LEDGER/f"{i:04}.json"
    if not f.exists():
        ranked=[]
        files={}
        if pkt["sample"]:
            files=project(row)
            m=Space.restore(P/"stable-4.npz")
            candidates=rank_edits(i,files,pkt,empty())[:192]
            groups=collections.defaultdict(list)
            for j,e in enumerate(candidates):
                path,lo,hi,text=e["edit"]
                line=files[path].count("\n",0,lo)+1
                groups[path].append((j,dict(lo=lo,hi=hi,text=text,op=e["op"],line=line,weight=1/(1+j/24))))
            scores=np.zeros(len(candidates))
            for path,group in groups.items():
                ids,edits=zip(*group)
                x=describe(files[path],([0],[]),edits)
                scores[list(ids)]=m.rank(x)+.1*x[:,1]
            ranked=[candidates[j]for j in np.argsort(-scores,kind="stable")[:LIMIT]]
        ans=choose(files,pkt,ranked,{})
        seal(f,dict(uid=row["uid"],answers=dict(effect=ans)))
    return dict(uid=row["uid"],prediction=sha(f))
if __name__=="__main__":
    require(sha(P/"stable-4.npz")==read(D/"stable.json")[-1]["sha"],"changed")
    seal(ROOT/"protocol.json",dict(files=fingerprint(),adapter=sha(__file__),grader=sha(HOME/"evaluation/delta_field_grade.py"),
        original=sha(OUT/"protocol.json"),model=sha(P/"stable-4.npz"),limit=LIMIT))
    with ProcessPoolExecutor(4)as pool:records=list(pool.map(work,range(len(tasks()))))
    seal(ROOT/"lock.json",records)
