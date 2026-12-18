"""Post-diagnosis transfer on the old 181-report replay. Frozen original issue reader."""
from discovery.field_trial import *
from discovery.guard_transfer import search
ROOT=HOME/"results/guard-v1"
LEDGER=STATE/"guard-v1"
ARMS=["analogy"]
def work(i):
    warnings.simplefilter("ignore")
    row=tasks()[i]
    pkt=base(i)
    p=pkt["sample"]
    f=LEDGER/f"{i:04}.json"
    if not f.exists():
        proposal=dict(n=0,proposal=None)
        if p:
            ex=p["derived"]if p["index"]<0 else signals(i)[p["index"]]
            proposal=search(project(row),p,ex["r"]["lines"])
            print(i,proposal["n"],bool(proposal["proposal"]),flush=True)
        seal(f,dict(uid=row["uid"],answers=dict(analogy=proposal)))
    return dict(uid=row["uid"],prediction=sha(f))
if __name__=="__main__":
    seal(ROOT/"protocol.json",dict(files=[sha(__file__),sha(HOME/"discovery/guard_transfer.py"),sha(HOME/"evaluation/guard_grade.py"),sha(OUT/"protocol.json")]))
    with ProcessPoolExecutor(2)as pool:outputs=list(pool.map(work,range(len(tasks()))))
    seal(ROOT/"lock.json",outputs)
