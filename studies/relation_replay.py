"""Post-score only. Replay every confirmation path that diverged and challenge a silent failure."""
import tempfile,random,json,zlib
from forma import predictive_session as ps,history,workload as sql,influence
from forma.paths import *
from . import deliberation_owner as owner
OUT=HOME/"results/relations"

def repair(root):
    stats=[]
    for i,rec in enumerate(read(owner.OUT/"scores.json")):
        if rec["rows"]["active"]["exact"]:continue
        env=owner.device(i)
        def observe(a,x):return env.transitions[x][a]
        packet=json.loads(zlib.decompress((owner.OUT/f"{i:02}.z").read_bytes()))["active"]
        m=influence.restore(packet,packet["source"])
        requests=[]
        for start,mask,value in rec["goals"]:
            req=dict(start=start,mask=mask,value=value)
            p=ps.simulate(packet,packet["source"],req)
            ok,seen=ps.replay(packet,observe,req,p)
            if any(y!=z for _,y,z in seen):requests.append(req)
        oracle=not requests
        if oracle:
            # Specifically marked intervention chosen using the reference. No evaluation credit.
            start,value=next((x,y) for x,row in enumerate(m.transitions) for a,y in enumerate(row)
                       if y!=observe(a,x) and y!=x and row.index(y)==a)
            requests=[dict(start=start,mask=255,value=value)]
        rng=random.Random(i+39203)
        seed=rng.randrange(2**30)
        goal=sum(1<<j for j in rng.sample(range(8),3))
        for j,req in enumerate(requests):
            path=root/f"{i}.{j}.db"
            outcomes=[]
            for budget in (336,0,144,0):
                with history.History(path) as h:
                    result=ps.run(h,"post-score",str(i),observe,req,width=3,bits=8,budget=budget,
                                  seed=seed,preference=goal)
                    restored=h.recall("post-score","dynamics")[result["scope"]]["packet"]
                    if not outcomes:
                        require(restored["observations"][:len(packet["observations"])]==packet["observations"]
                                and restored["fields"]==packet["fields"],"Did not reproduce the original model")
                    result["exact_after"]=influence.restore(restored,restored["source"]).transitions==env.transitions
                    result["commits"]=h.audit()["depth"]
                    outcomes.append(result)
            require(outcomes[0]["refuted"] and outcomes[0]["status"]=="hold"
                    and outcomes[1]["status"]=="hold" and not outcomes[1]["checked"],"Reused refuted route")
            print(i,j,oracle,[(r["status"],r["acquired"],r["exact_after"])for r in outcomes],flush=True)
            stats.append(dict(device=i,index=j,diagnostic_oracle=oracle,request=req,outcomes=outcomes))
    return stats

def database(root):
    outputs=[]
    for version in sql.VERSIONS:
        with sql.sandbox(version) as (revision,obs):
            for j,mode in enumerate(("confirmed","offline","without-read","publish")):
                req=sql.goals(mode)
                req.pop("request")
                with history.History(root/"db.sqlite") as h:
                    if not j and outputs:
                        try:ps.run(h,"sql",revision,obs,req,width=8)
                        except ValueError as ex:require("No matching revision" in str(ex),"Unexpected rejection")
                        else:raise AssertionError("Wrong revision recalled")
                    entry=ps.run(h,"sql",revision,obs,req,width=8,budget=1800 if j==0 else 0,actions=22000)
                    require(entry["recalled"]==bool(j),"Missing or unsafe recall")
                    entry["commits"]=h.audit()["depth"]
                    print(version,mode,entry["status"],entry["checked"],flush=True)
                    outputs.append(dict(version=version,goal=mode,entry=entry))
    return outputs

def main():
    with tempfile.TemporaryDirectory() as tmp:
        root=Path(tmp)
        rows=repair(root)
        db=database(root)
    seal(OUT/"replay.json",dict(script=sha(__file__),bridge=sha(ps.__file__),adapter=sha(sql.__file__),
             corrections=rows,database=db))
if __name__=="__main__":main()
