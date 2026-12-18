"""Synthesize a candidate ordering expression from the relative cost of reaching a consistent program."""
import json,zlib,math
from . import reciprocal as original, dynamics as d,procedure_memory as mem
from .paths import read,require,key,sha,HOME

POLICY=HOME/"results/procedures/shape_program.json"

def features(reader):
    choices=original.options(reader,8)
    rows=[]
    for size,bal,pair,(p,q) in choices:
        n,m=sum(p),sum(q)
        blocks=[p[pair[0][i]]*q[pair[1][i]] for i in range(4)]
        rows.append([size-(n+m),bal,abs(n-m),n+m,max(n,m),min(n,m),max(blocks),min(blocks),
                     sum(blocks),max(*p,*q),min(*p,*q),abs(p[0]-p[1])*abs(q[0]-q[1]),
                     abs(max(blocks)-min(blocks)),1.0,2.0])
    return choices,rows


def rank(reader,policy):
    candidates,rows=features(reader)
    order=sorted(range(len(rows)),key=lambda i:mem.value(policy,rows[i]))
    return [candidates[i] for i in order]


def train():
    import numpy as np
    # Search a grammar of features, not a list of predefined orderings.
    teacher=[]
    for sub,arm in (("intuition/mutual","pair"),("intuition/confirmation/mutual","checked"),
                    ("procedures/hidden/mutual","project")):
        folder=HOME/"results"/sub
        for i,h in sorted(read(folder/"lock.json")["archives"].items()):
            path=folder/f"{int(i):02}.z"
            require(sha(path)==h,"Changed prior")
            packet=json.loads(zlib.decompress(path.read_bytes()))[arm]["packet"]
            prog=packet.get("pair")
            if not prog or packet["conflicts"]:continue
            graph=original.compile_pair(prog)
            require(all(graph.forecast(x)==y for x,y in packet["records"]),"Contradicted program")
            reader=d.Instrument(3,lambda x:None,"train",121)
            reader.responses={tuple(x):y for x,y in packet["records"][:121]}
            candidates,rows=features(reader)
            index=next(j for j,(_,_,cuts,shape) in enumerate(candidates)
                       if key([cuts,shape])==key([prog["cuts"],prog["shapes"]]))
            teacher.append((rows,index,h))
    X=np.concatenate([np.array(row) for row,j,h in teacher]).T
    bounds=np.cumsum([0]+[len(row) for row,j,h in teacher])
    ids=np.repeat(np.arange(len(teacher)),np.diff(bounds))
    target=bounds[:-1]+np.array([j for row,j,h in teacher])
    previous=np.arange(X.shape[1])<target[ids]
    bank=[]
    seen=set()
    def admit(expr,row,cost):
        cmp=row-row[target[ids]]
        beats=(cmp<0)|((cmp==0)&previous)
        signature=hash(beats.tobytes())
        if signature in seen:return
        seen.add(signature)
        skipped=np.add.reduceat(beats.astype(np.int32),bounds[:-1])
        loss=np.log1p(skipped).mean()+.006*cost
        bank.append((float(loss),cost,expr,row))
    for j,row in enumerate(X):admit(j,row,1)
    for _ in range(4):
        for _,cost,expr,row in sorted(bank,key=lambda t:t[0])[:16]:
            for j,right in enumerate(X):
                for op,new in (("+",row+right),("-",row-right),("*",row*right),("max",np.maximum(row,right)),("min",np.minimum(row,right))):
                    admit((op,expr,j),new,cost+1)
                admit(("-",j,expr),right-row,cost+1)
    best=min(bank,key=lambda t:t[0])
    return dict(loss=best[0],expression=best[2],considered=len(seen),teachers=[h for row,i,h in teacher],
                script=sha(__file__))
if __name__=="__main__":
    from .paths import seal
    result=train()
    print(result["expression"],len(result["teachers"]),result["considered"])
    seal(POLICY,result)
