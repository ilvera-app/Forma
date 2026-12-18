"""Pool disjoint fresh evaluations of the identical eight- and sixteen-stage checkpoints."""
from forma.paths import *
import numpy as np
from collections import Counter

D=HOME/"results/coordinate-v1"
P=STATE/"coordinate-v1"
RUNS=[("implicit","7",None),("continuation","7","15"),("correction","eighth","before"),("revision","eighth","before")]

def aggregate(lists):
    totals=Counter()
    by_domain=Counter()
    for data in lists:
        by_domain.update(data["domains"])
        totals.update({k:data[k]for k in ("total","n","wins","losses")})
    n=totals["n"]
    wins=totals["wins"]
    losses=totals["losses"]
    counts=np.random.default_rng(4134511).multinomial(n,[wins/n,losses/n,1-(wins+losses)/n],10000)
    bounds=np.quantile((counts[:,0]-counts[:,1])/n,[.025,.975])
    return dict(**totals,domains=dict(by_domain),rate=totals["total"]/n,delta=(wins-losses)/n,ci=bounds.tolist())

def audit():
    seen=set()
    cached={}
    panels={}
    files={}
    for run,eight,sixteen in RUNS:
        d=D/run/"general"
        p=P/run/"general"
        s=read(d/"protocol.json")
        require(all(sha(HOME/f)==digest for f,digest in s["files"].items()),"code changed")
        require(read(d/"lock.json")==dict(version=key(s),answers=sha(p/"answers.json")),"answer lock")
        score=read(d/"scores.json")
        original=read(p/"answers.json")["original"]
        files[run]=sha(d/"scores.json")
        versions=dict(previous="previous",eight=eight)
        if sixteen:versions.update(sixteen=sixteen)
        for tag,jobs in s["jobs"].items():
            if tag=="original":
                for k,v in versions.items():
                    require(cached.setdefault(k,original[v])==original[v],"inconsistent fixed panel")
                continue
            ids=[j for _,j in jobs]
            require(len(set(ids))==len(ids)and seen.isdisjoint(ids),"repeated seed")
            seen.update(ids)
            family="fresh"if tag.startswith("fresh")else tag
            for k,v in versions.items():
                panels.setdefault(family,{}).setdefault(k,[]).append(score[tag]["actions"][v])
            if sixteen:panels[family].setdefault("eight_matched",[]).append(score[tag]["actions"][eight])
    out={name:{k:aggregate(v)for k,v in xs.items()}for name,xs in panels.items()}
    for name,v in out.items():
        print(name,{k:[s["total"],s["n"],s["wins"],s["losses"]]for k,s in v.items()})
    seal(D/"audit.json",dict(files=files,source=sha(__file__),panels=out))
if __name__=="__main__":audit()
