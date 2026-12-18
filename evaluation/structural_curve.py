"""Original repeated holdout. Leakage guard and sealed predictions before grading."""
from discovery.structural_growth import *
from evaluation.growth_learning import load
from discovery.growth_rank import Relative
import time,sys
def run():
    hold=load("growth","fresh")
    seal(D/"protocol.json",dict(files=[sha(__file__),sha(D/"fit.json"),sha(HOME/"results/delta-v1/growth-lock.json")],
                               metric="first passing suggestion. Doubling previous final 46 requires 92. All 180 count."))
    segments=[(v["source"],v["baseline"],v["actions"])for v in hold]
    z=[features(*v)for v in segments]
    models=[restore(j)for j in range(7)]
    decisions=[ [np.argsort(-m.rank(x),kind="stable")[:5].tolist()for x in z]for m in models]
    seal(P/"predictions.json",decisions)
    seal(D/"lock.json",dict(protocol=sha(D/"protocol.json"),outputs=key(decisions)))
    old=Relative.restore(STATE/"delta-v1/curve/relative-6.npz")
    elapsed={"old":[],"new":[]}
    for repeat in range(6):
        for tag in (["old","new"]if repeat%2==0 else ["new","old"]):
            s=time.perf_counter()
            for v in segments:
                if tag=="new":models[-1].rank(features(*v))
                else:old.rank(describe(*v))
            if repeat:elapsed[tag].append(time.perf_counter()-s)
    print("seconds",{k:np.median(v)for k,v in elapsed.items()})
    if not (D/"time.json").exists():seal(D/"time.json",elapsed)
def grade():
    outs=read(P/"predictions.json")
    require(key(outs)==read(D/"lock.json")["outputs"],"predictions")
    hold=load("growth","fresh")
    results=[]
    old=set()
    for rec,decisions in zip(read(D/"fit.json")["log"],outs,strict=True):
        wins=set()
        five=0
        for i,(r,choices)in enumerate(zip(hold,decisions,strict=True)):
            y=r["outcomes"]
            correct=[bool(y[k]and all(y[k]))for k in choices]
            if correct and correct[0]:wins.add(i)
            five+=int(any(correct))
        results.append(dict(n=rec["n"],first=len(wins),five=five,lost=len(old-wins),train_lost=rec["lost"]))
        old=wins
    print(results)
    seal(D/"scores.json",results)
if __name__=="__main__":
    if sys.argv[1]=="run":run()
    grade()
