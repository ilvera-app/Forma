"""An all-label capacity diagnostic after scoring. Never counts as a held-out pass."""
from .carry_data import OUT,LOCAL
from .common_guest import measure
from forma import unified,unified_search as u
from forma.paths import *
from concurrent.futures import ProcessPoolExecutor
from collections import Counter
import warnings

def init():
    global agent
    agent=unified.Student()
def solve(rows):
    knowledge,_=agent.bank.consult(rows)
    ts,cost=u.search(rows,knowledge)
    return u.print_program(ts[0],len(rows[0][0]))if ts else None
def run():
    warnings.simplefilter("ignore")
    fixed=read(OUT/"ledger.json")
    obs=read(LOCAL/"visible-8.json")
    later=read(LOCAL/"later.json")
    rows={k:obs[k]+r["rows"]for k,r in later.items()}
    with ProcessPoolExecutor(4,initializer=init)as pool:
        chosen=dict(zip(rows,pool.map(solve,rows.values()),strict=True))
    tasks=[(k,t,rows[k])for k,t in chosen.items()if t]
    flags,proof=measure(tasks)
    score=Counter()
    for k,t in chosen.items():
        known=any(v["possible"]for v in fixed[k]["rounds"]["8"].values())
        now=bool(flags.get((k,t))and all(flags[k,t]))
        score["prior_possible"]+=known
        score["all_evidence_fit"]+=now
        score["recovered"]+=now and not known
        score["lost"]+=known and not now
        score["neither"]+=not(known or now)
    print(score,seal(OUT/"diagnostic.json",dict(script=sha(__file__),original=sha(OUT/"scores.json"),
           counts=score,proof=proof,diagnostic_only=True)))
if __name__=="__main__":run()
