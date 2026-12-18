"""Conservative post-hoc check for lost Boolean return contracts."""
from .joint_human import *
from collections import Counter
import numpy as np
def consistent(src,entry):
    f=next(n for n in ast.parse(src).body if isinstance(n,ast.FunctionDef)and n.name==entry)
    returns=[n.value for n in ast.walk(f)if isinstance(n,ast.Return)]
    return bool(returns)and all(isinstance(n,ast.Constant) and type(n.value)is bool for n in returns)
def main():
    pin()
    rows=read(R/"scores.json")["rows"]
    checks=read(R/"audit.json")["checks"]
    public=read(F/"public.json")
    data=[]
    for t,(r,ch)in enumerate(zip(rows,checks,strict=True)):
        proposals=read(F/"proposals"/f"{t}.json")["answers"]
        v=public[r["i"]]
        src,actions=catalogue(v)
        boolean=consistent(src,v["entry_point"])
        row=dict(i=r["i"])
        for arm in arms:
            ids=proposals[arm]["chosen"]
            code=patch(src,[actions[j]for j in ids])
            keep=not boolean or consistent(code,v["entry_point"])
            row[arm]=int(ch.get(arm)=="pass"and keep)
        data.append(row)
    summary={}
    for arm in arms:
        diffs=np.array([r["joint"]-r[arm]for r in data])
        summary[arm]=dict(solved=sum(r[arm]for r in data),wins=int(sum(diffs>0)),losses=int(sum(diffs<0)),
            ci=np.quantile(np.random.default_rng(746).choice(diffs,(10000,len(data))).mean(1),[.025,.975]).tolist())
    print(summary)
    seal(R/"contracts.json",dict(summary=summary,rows=data))
if __name__=="__main__":main()
