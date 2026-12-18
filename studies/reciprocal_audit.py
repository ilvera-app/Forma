from collections import Counter
import json,zlib
from forma import reciprocal as model,dynamics as d
from forma.paths import *
from . import reciprocal_owner as owner
from .signal_audit import compare

def main():
    out=owner.OUT
    lock=read(out/"lock.json")
    require(owner.sources()==lock["sources"]==read(out/"before.json")["sources"],"Mixed versions")
    scores=read(out/"scores.json")
    require(len(scores)==40,"Incomplete")
    unknown=0
    for i,r in enumerate(scores):
        path=out/f"{i:02}.z"
        h=lock["archives"][str(i)]
        require(sha(path)==h and key(owner.grade(i,h))==key(r),"Incorrect score")
        data=json.loads(zlib.decompress(path.read_bytes()))
        m=owner.device(i)
        for arm in owner.ARMS:
            k=data[arm]["packet"]
            require(len({tuple(x)for x,y in k["records"]})==len(k["records"])==k["added"]<=384 and
                   sum(len(x)for x,y in k["records"])==k["steps"]<=2000,"Incorrect effort")
            p=d.Dynamics.restore(k["model"]) if k["model"] else None
            if k.get("pair"):require(model.compile_pair(k["pair"])==p,"Broken graph")
            require(compare(m,p)[0]==r["rows"][arm]["exact"],"Unverified model")
        unknown+=int(data["pair"]["packet"]["unknown"]>0)
    for arm in owner.ARMS:
        totals=Counter()
        for row in scores:
            totals.update({k:v for k,v in row["rows"][arm].items() if type(v)==int})
        require(totals==read(out/"summary.json")["all"][arm],"Inconsistent totals")
    seal(out/"audit.json",dict(script=sha(__file__),systems=40,
        arms=owner.ARMS,limited=unknown,scores=sha(out/"scores.json"),summary=sha(out/"summary.json")))
    print("verified",unknown,"systems with at least one solver cutoff")

if __name__=="__main__":main()
