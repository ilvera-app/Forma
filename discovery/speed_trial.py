"""Frozen temporal models. Count CPU work separately from symbolic operations."""
from .time_trial import *
from .intuition import bench

def measure():
    files=read(DEST/"lock.json")
    results=[]
    for kind in KINDS:
        for i in range(6):
            name=f"{kind}/{i:02}.bin"
            require(sha(BANK/name)==files[name],"changed device")
            r=next(r for r in load(kind,i)["records"]if r["arm"]=="learned"and r["j"]==0)
            results.append(dict(kind=kind,i=i,**bench(r["versions"][-1][1],28815+i)))
    totals={}
    for mode in ["plans","noise"]:
        totals[mode]={k:sum(r[mode]["ns"][k]for r in results)for k in ["direct","learned","fixed"]}
        totals[mode].update({k:sum(r[mode][k]for r in results)for k in ["unique","compressed","raw"]})
    for k in ["build","fixed_build","invented","depth","longest"]:totals[k]=sum(r[k]for r in results)
    print(totals)
    f=DEST/"speed.json"
    if not f.exists():seal(f,dict(results=results,totals=totals,source=sha(HOME/"discovery/intuition.py")))
if __name__=="__main__":measure()
