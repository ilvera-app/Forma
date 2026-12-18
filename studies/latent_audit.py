from collections import Counter
import json,zlib
from forma import dynamics as d
from forma.paths import *
from . import latent_owner as owner
from .signal_audit import compare,compile_program,witness


def main():
    out=owner.OUT
    lock=read(out/"lock.json")
    require(owner.sources()==lock["sources"]==read(out/"before.json")["sources"],"Mixed versions")
    scores=read(out/"scores.json")
    arms=owner.ARMS
    branches=Counter()
    for i,r in enumerate(scores):
        path=out/f"{i:02}.z"
        h=lock["archives"][str(i)]
        require(sha(path)==h and key(owner.grade(i,h))==key(r),"Tamper or score mismatch")
        data=json.loads(zlib.decompress(path.read_bytes()))
        m=owner.device(i)
        first=data["signal"]["packet"]
        last=data["hybrid"]["packet"]
        branches[last["method"]]+=1
        require(last["records"][:len(first["records"])]==first["records"],"Uncharged measurements")
        if last["method"]=="aliases":
            require(last["first"]["receipt"]==first["digest"] and (first["conflicts"] or not first["model"]),
                    "Improper branch")
        else:require(first==last,"Unexpected replacement")
        for arm in arms:
            k=data[arm]["packet"]
            require(len({tuple(x)for x,y in k["records"]})==len(k["records"])==k["added"]<=384 and
                   sum(len(x)for x,y in k["records"])==k["steps"]<=2000,"Incorrect effort")
            p=d.Dynamics.restore(k["model"]) if k["model"] else None
            if k.get("program"):require(compile_program(k["program"])[0]==p,"Broken graph")
            require(compare(m,p)[0]==r["rows"][arm]["exact"],"Unverified model")
    pairs={}
    for arm in arms:
        totals=Counter()
        for row in scores:
            totals.update({k:v for k,v in row["rows"][arm].items() if type(v)==int})
        require(totals==read(out/"summary.json")["all"][arm],"Inconsistent totals")
        diff=[r["rows"]["hybrid"]["passed"]-r["rows"][arm]["passed"] for r in scores]
        pairs[arm]=dict(wins=sum(x>0 for x in diff),losses=sum(x<0 for x in diff),ties=diff.count(0))
    seal(out/"audit.json",dict(script=sha(__file__),comparison=sha(OUTSIDE),systems=len(scores),
        arms=arms,branches=dict(branches),paired=pairs,scores=sha(out/"scores.json"),summary=sha(out/"summary.json")))
    print(branches,pairs)

OUTSIDE=HOME/"studies/signal_audit.py"
if __name__=="__main__":main()
