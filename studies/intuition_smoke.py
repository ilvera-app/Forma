"""Restart, replay and corruption checks for the accelerated simulator session."""
import tempfile
from pathlib import Path
from forma import intuition_session as session,history,dynamics as d,workload as sql,reflex
from forma.paths import *
from .intuition_owner import ROOT


def main():
    report=[]
    with tempfile.TemporaryDirectory() as root:
        path=Path(root)/"example.db"
        for schema in sql.VERSIONS:
            with sql.sandbox(schema) as (rev,fn):
                def observe(seq):
                    y=fn(tuple((sql.QUEUE,sql.READ,sql.FLUSH)[a] for a in seq))
                    return {sql.IDLE:0,sql.EMPTY:0,sql.ONE:1,sql.MANY:2,sql.PENDING:3}[y]
                def request(start):
                    return dict(starts=[start],requirements=[d.Need("one committed",(1,),(1,))],
                                allowed=[0,1,2],limit=3)
                with history.History(path) as h:
                    s=session.Session(h,"demo",rev,observe)
                    require(s._memory() is None,"Cross-revision recall")
                    learned=s.learn()
                    require(learned["checked"],"Failed review")
                    packet=s._memory()
                    guard=reflex.Recall()
                    guard.bind(packet,s.source)
                    for args in [(s.source,"different"),("another",packet["digest"])]:
                        try:guard.get(*args)
                        except ValueError:pass
                        else:raise ValueError("Reused stale knowledge")
                    guard.revoke()
                    try:guard.get(s.source,packet["digest"])
                    except ValueError:pass
                    else:raise ValueError("Used revoked graph")
                with history.History(path) as h:
                    s=session.Session(h,"demo",rev,observe)
                    attempts=[s.run(**request(start)) for start in [(),(0,),(0,0)]]
                    require([r["reused"] for r in attempts]==[False,True,True],"Unexpected reuse")
                    require([r["status"] for r in attempts]==["checked","checked","checked" if schema=="unique" else "hold"],
                           "Unexpected SQLite result")
                    # An unexpected response at a previously measured position must invalidate the index.
                    s.observe=lambda x:(observe(x)+1)%4
                    broken=s.run(**request(()))
                    require(broken["status"]=="hold" and s.index is None,"Missed contradictory reading")
                    withhold=s.run(**request(()))
                    require(withhold["status"]=="hold" and not withhold["checked"],"Reused compromised belief")
                    report.append(dict(schema=schema,learning=learned,results=attempts,blocked=broken,depth=h.audit()["depth"]))
                    print(schema,[r["status"] for r in attempts])
    seal(ROOT/"session.json",dict(script=sha(__file__),bridge=sha(session.__file__),reports=report))

if __name__=="__main__":main()
