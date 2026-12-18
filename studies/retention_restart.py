"""Replay across disk restarts. Compare every response and query with the original sealed learner."""
import json,zlib,tempfile
from . import portfolio_owner as o
from forma.persistent_learner import PersistentLearner
from forma.paths import *


def audit():
    root=o.OUT
    lock=read(root/"before.json")
    require(lock["sources"]==o.sources(),"Different benchmark")
    hashes=read(root/"lock.json")
    sizes=[]
    restarts=cases=events=0
    with tempfile.TemporaryDirectory() as directory:
        path=Path(directory)/"memory.json"
        for i,sess in enumerate(lock["sessions"]):
            trial=root/f"{i:02}-learned.z"
            require(sha(trial)==hashes[trial.name],"Changed trial")
            original=json.loads(zlib.decompress(trial.read_bytes()))
            agent=PersistentLearner()
            for j,(r,prev) in enumerate(zip(sess["cases"],original["trials"],strict=True)):
                if j%6==0 and j:
                    agent.save(path)
                    sizes.append(path.stat().st_size)
                    agent=PersistentLearner.load(path)
                    restarts+=1
                _,m=o.get(r)
                log=[]
                def ask(x):
                    y=o.observe(m,x)
                    log.append([list(x),y])
                    return y
                packet=agent.answer(ask,r["seed"])
                require(log==prev["events"] and all(key(v)==key(prev[k])for k,v in packet.items()if k!="ns"),
                        "Continuity failure")
                cases+=1
                events+=len(log)
        doc=read(path)
        doc["state"]["tick"]+=1
        atomic(path,canonical(doc))
        try:PersistentLearner.load(path)
        except ValueError:pass
        else:raise AssertionError("Corruption accepted")
    result=dict(restarts=restarts,cases=cases,events=events,max_bytes=max(sizes),corruption_rejected=True,
                source=sha(HOME/"forma/persistent_learner.py"),audit=sha(__file__))
    seal(root/"continuity.json",result)
    print(result)


if __name__=="__main__":audit()
