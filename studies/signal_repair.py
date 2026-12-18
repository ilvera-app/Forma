from .latent_smoke import *
from forma import signal_repair as fix


def repeat(root):
    data=[]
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
            request=dict(starts=[x],requirements=needs,allowed=[0,1,2])
            p=d.policy(graph,**request)
            if not p["plan"] or d.enact(env.forecast,x,p,needs)["passed"]:continue
            with history.History(db) as h:
                learning=ls.learn(h,"repair",str(i),env.forecast,seed=seed)
                original=h.recall("repair","dynamics")[learning["scope"]]["packet"]
                require(original["model"]==packet["model"] and original["records"][:len(packet["records"])]==packet["records"],
                        "Different starting point")
                failed=ls.run(h,"repair",str(i),env.forecast,request)
                require(failed["status"]=="hold" and failed["refuted"],"Missed original error")
            with history.History(db) as h:
                report=fix.repair(h,"repair",str(i),env.forecast,seed=seed+1)
                revised=h.recall("repair","dynamics")[learning["scope"]]["packet"]
                model=d.Dynamics.restore(revised["model"]) if revised.get("model") else None
                require(revised["records"][:len(original["records"])]==original["records"],"History lost")
            with history.History(db) as h:
                new=ls.run(h,"repair",str(i),env.forecast,request)
                depth=h.audit()["depth"]
            data.append(dict(device=i,before=failed,report=report,after=new,depth=depth,
                         exact=bool(model and model.difference(env) is None)))
            print(i,report,new["status"],data[-1]["exact"])
    return data


if __name__=="__main__":
    with tempfile.TemporaryDirectory() as t:
        result=repeat(Path(t))
        seal(owner.OUT/"repair.json",dict(script=sha(__file__),repair=sha(fix.__file__),post_score=result))
