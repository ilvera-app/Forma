"""Non-scoring test of recall, scope isolation and recovery on the existing SQLite workload."""
import random,tempfile,json,zlib
from forma import latent_session as ls, history, workload as sql,dynamics as d
from forma.paths import *
from . import signal_owner as owner


def database(root):
    scenes=[]
    for v in sql.VERSIONS:
        with sql.sandbox(v) as (rev,fn):
            def observe(seq):
                y=fn(tuple((sql.QUEUE,sql.READ,sql.FLUSH)[a] for a in seq))
                return {sql.IDLE:0,sql.EMPTY:0,sql.ONE:1,sql.MANY:2,sql.PENDING:3}[y]
            db=root/'demo.db'
            request=dict(starts=[()],requirements=[d.Need('one committed',(1,),(1,))],allowed=[0,1,2],limit=3)
            with history.History(db) as h:
                try:ls.run(h,'sqlite',rev,observe,request)
                except ValueError as ex:require("No matching revision" in str(ex),"Unexpected rejection")
                else:raise ValueError("Cross-revision recall")
                learned=ls.learn(h,'sqlite',rev,observe)
            answers=[]
            for start in [(),(0,),(0,0)]:
                with history.History(db) as h:
                    r=ls.run(h,'sqlite',rev,observe,dict(request,starts=[start]))
                    require(r["acquired"]==0 and r["recalled"] and
                            (r["status"]=="checked")==bool(v=="unique" or len(start)<2),"Unexpected decision")
                    r["depth"]=h.audit()["depth"]
                    answers.append(r)
            scenes.append(dict(schema=v,learning=learned,answers=answers))
            print(v,[r["status"]for r in answers])
    return scenes


def challenge(root):
    # Reopen the first study after scoring. Choose every case with a wrong offer.
    cases=[]
    for i,rec in enumerate(read(owner.OUT/"scores.json")):
        if not rec["rows"]["signal"]["wrong"]:continue
        env=owner.device(i)
        rng=random.Random(i+37825929)
        rng.randrange(4)
        seed=rng.randrange(2**32)
        packet=json.loads(zlib.decompress((owner.OUT/f"{i:02}.z").read_bytes()))["signal"]["packet"]
        graph=d.Dynamics.restore(packet["model"])
        db=root/f"repair{i}.db"
        for x,needs in owner.tasks(i,env)[0]:
            request=dict(starts=[x],requirements=needs,allowed=range(3))
            p=d.policy(graph,**request)
            request["allowed"]=list(range(3))
            if not p["plan"] or d.enact(env.forecast,x,p,needs)["passed"]:continue
            log=[]
            for attempt in range(3):
                with history.History(db) as h:
                    learning=ls.learn(h,"repair",str(i),env.forecast,seed=seed+attempt,budget=384 if not attempt else 144,
                            actions=2000 if not attempt else 1600)
                    k=h.recall("repair","dynamics")[learning["scope"]]["packet"]
                    if not attempt:
                        require(k["model"]==packet["model"] and k["records"][:len(packet["records"])]==packet["records"],
                                "Different starting point")
                    model=d.Dynamics.restore(k["model"]) if k["model"] else None
                with history.History(db) as h:
                    outcome=ls.run(h,"repair",str(i),env.forecast,request)
                    log.append(dict(learning=learning,outcome=outcome,depth=h.audit()["depth"],
                               exact=bool(model and model.difference(env) is None)))
                if outcome["status"]=="checked":break
            print("recovery",i,[(v["outcome"]["status"],v["learning"]["conflicts"],v["exact"]) for v in log])
            require(log[0]["outcome"]["status"]=="hold","Failed to stop incorrect offer")
            cases.append(dict(device=i,log=log))
    return cases


if __name__=="__main__":
    with tempfile.TemporaryDirectory() as t:
        root=Path(t)
        result=dict(script=sha(__file__),bridge=sha(ls.__file__),adapter=sha(sql.__file__),
                    database=database(root),post_score=challenge(root))
        seal(owner.OUT/"session.json",result)
