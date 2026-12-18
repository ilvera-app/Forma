"""Small development-only checkpoint. Never included in the benchmark starting memory."""
import random,tempfile
from pathlib import Path
from forma.persistent_learner import PersistentLearner
from forma.paths import HOME,read,seal,require,key
from . import retention_owner as root,trace_owner,compile_owner,portfolio_owner,limits_owner,contrast_owner


def develop():
    blocked=set()
    for owner in (trace_owner,compile_owner,portfolio_owner,limits_owner,contrast_owner):
        blocked.update(r["identity"] for s in read(owner.OUT/"before.json")["sessions"]for r in s["cases"])
    # Independent demonstration stream. Each task generates new sensor values.
    rng=random.Random(1374)
    memory=PersistentLearner()
    audit=[]
    for j,n in enumerate([10,14,9,13,16,15,12,11,19,21,24,17,25,30,31,34,13]):
        labels=rng.choices(range(3),k=n)+[3]
        actions=(1,-1,3,0) if j<7 or j%3==0 else (3,1,0,-1)
        table=[[max(0,min(i+a,n)) if a else 0 for a in actions]for i in range(n+1)]
        signature=key(dict(delta=table,output=labels))
        require(signature not in blocked,"Scored example")
        def observe(x):
            q=0
            for a in x:q=table[q][a]
            return labels[q]
        result=memory.answer(observe,n)
        audit.append(dict(signature=signature,queries=result["probes"],route=result["route"]))
    with tempfile.TemporaryDirectory() as folder:
        path=Path(folder)/"development.json"
        memory.save(path)
        loaded=PersistentLearner.load(path)
        require(key(memory.snapshot())==key(loaded.snapshot()),"Checkpoint mismatch")
        seal(root.OUT/"development.json",read(path))
        seal(root.OUT/"development-log.json",audit)
        print(len(loaded.rows),"transition tables,",len(loaded.programs),"procedures,",path.stat().st_size,"bytes")


if __name__=="__main__":develop()
