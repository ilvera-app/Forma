"""Freeze both panels before opening any grading data."""
from .sense_replay_read import project,read,sha,key,seal,require,HOME,STATE,P,D,ProcessPoolExecutor,warnings
from discovery.inquest import experiment
import time,sys
ARMS=["first","random","active"]
LIMIT=96
ROOT=HOME/"results/inquest-v1"
OUT=STATE/"inquest-v1"
PANELS={"replay":"","fresh":"inquest-"}
def design():
    hashes={p:sha(HOME/p)for p in ["discovery/inquest.py","evaluation/inquest_run.py","evaluation/inquest_grade.py",
        "discovery/repository_mind.py","discovery/active_report.py","discovery/growth_repairs.py","discovery/issue_analogy.py",
        "discovery/guard_transfer.py","discovery/value_repair.py","state/structural-v1/restart/constrained-5.npz"]}
    panels={}
    for name,prefix in PANELS.items():
        meta=read(D/(prefix+"cases.json"))
        rows=read(P/(prefix+"public.json"))
        require(key(rows)==meta["public"]and len(rows)==meta["n"],"cases")
        panels[name]=key(meta)
    return seal(ROOT/"v2-design.json",dict(files=hashes,panels=panels,arms=ARMS,limit=LIMIT,goal="25% strict, unchanged V2"))
def run(job):
    warnings.simplefilter("ignore")
    name,i=job
    out=OUT/name/f"issue-{i}.json"
    if out.exists():return sha(out)
    row=read(P/(PANELS[name]+"public.json"))[i]
    start=time.monotonic()
    pkt,result=experiment(project(row),row["brief"],LIMIT)
    print(name,i,pkt["stats"]["ran"],"test"in pkt,round(time.monotonic()-start,1),flush=True)
    return seal(out,dict(pkt=pkt,**result))
if __name__=="__main__":
    protocol=design()
    with ProcessPoolExecutor(4)as pool:
        locks={name:list(pool.map(run,[(name,i)for i in range(read(D/(prefix+"cases.json"))["n"])]))for name,prefix in PANELS.items()}
    seal(ROOT/"v2-lock.json",dict(protocol=protocol,panels=locks))
