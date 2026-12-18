"""Independent finite transition audit. Frozen forecasts are sealed before simulator labels are read."""
from evaluation.novel_continuity import D,P,design,observe
from discovery.active_continuity import Memory
from discovery.exact_phase import PhaseCode
from forma.paths import *
import numpy as np,torch,sys
R=D/"audit"
G=P/"audit"

def public():
    x=torch.arange(64)[:,None].bitwise_and(1<<torch.arange(6))>0
    a=torch.arange(16)[:,None].bitwise_and(1<<torch.arange(4))>0
    return x.repeat_interleave(16,0)*2.-1,(a.repeat(64,1)*2.-1)[:,None]

def protocol():
    s=design()
    require(read(D/"lock.json")==dict(version=key(s),answers=sha(P/"answers.json")),"existing answers")
    p=dict(files=[sha(__file__),sha(HOME/"discovery/exact_phase.py"),sha(D/"lock.json"),sha(D/"scores.json")],
            goal="All 1024 transitions per context. Phase code must also reproduce every input and commute on every update. All unproved systems reported.")
    seal(R/"protocol.json",p)
    return s,p

@torch.inference_mode()
def run(s,p):
    torch.set_num_threads(2)
    x,a=public()
    rows=[]
    for j,item in enumerate(read(P/"answers.json")):
        path=P/f"world-{12*j}.pt"
        require(sha(path)==item["model"],"checkpoint")
        m=Memory.load(path)
        record=[dict(kind="other")for _ in range(m.n)]
        for ids,layer in m.temporal:
            phase=PhaseCode(layer)
            # Verify the quantized decoder on the full observation space. Store only
            # identity checks and codes for the offline audit, never in the predictor.
            z=x[None,::16].expand(len(ids),-1,-1)
            code=phase.encode(z)
            response=phase.decode(code)
            identity=((response*z)>0).all((1,2))
            step=phase.advance(code.repeat_interleave(16,1),a[None].expand(len(ids),-1,-1,-1))
            for k,idx in enumerate(ids):
                record[idx]=dict(kind="phase",identity=bool(identity[k]),codes=code[k].tolist(),next=step[k].tolist(),
                    quantization=float(phase.residual[k]),margin=float(response[k].abs().min()))
        for ids,ctx in m.bound:
            u=torch.cat([x,a[:,0]],1)[None].expand(len(ids),-1,-1)
            logits=m.net.read(ctx,u)
            for k,idx in enumerate(ids):
                record[idx]=dict(kind="tensor",result=((logits[k]>0).long()@(1<<torch.arange(6))).tolist(),
                                  margin=float(logits[k].abs().min()))
        if m.slow is not None:
            ids,slow=m.slow
            if slow.extra is not None:
                # The policy follows one sign-rounded transition at every length
                # only if its weight strictly exceeds the other two votes combined.
                extra=slow.extra
                weights=extra.weights
                size=len(weights)
                v=extra.votes(x[None].expand(size,-1,-1),a[None].expand(size,-1,-1,-1))
                for k,idx in enumerate(ids[slow.indices]):
                    for r,kind in ((1,"inverse"),(2,"rotation")):
                        if weights[k,r]>.5001:
                            record[idx]=dict(kind=kind,weight=float(weights[k,r]),
                                result=((v[k,:,:,r]>0).long()@(1<<torch.arange(6))).tolist())
        rows.extend(record)
    require(len(rows)==len(s["systems"]),"all worlds")
    seal(R/"lock.json",dict(version=key(p),answers=seal(G/"transitions.json",rows)))

def grade(s,p):
    require(read(R/"lock.json")==dict(version=key(p),answers=sha(G/"transitions.json")),"lock")
    x,a=[t.numpy()>0 for t in public()]
    summary={}
    details=[]
    for j,(row,(name,i)) in enumerate(zip(read(G/"transitions.json"),s["systems"],strict=True)):
        kind=row["kind"]
        label=(observe(name,i,x,a)>0).astype(int)@(1<<np.arange(6))
        if kind=="phase":
            valid=(np.asarray(row["codes"])[label]==row["next"]).all(1)
            ok=bool(row["identity"] and row["margin"]>1e-8 and valid.all())
        elif kind!="other":
            valid=label==row["result"]
            ok=bool(valid.all() and row.get("margin",1)>1e-6)
        else:
            valid=None
            ok=False
        stats=summary.setdefault(name,dict(verified=0,total=0,uncovered=0))
        stats["total"]+=1
        stats["verified"]+=int(ok)
        stats["uncovered"]+=int(valid is None)
        details.append(dict(index=j,world=name,kind=kind,verified=ok,
            correct=None if valid is None else int(valid.sum()),**{k:row[k]for k in ("identity","margin","quantization","weight")if k in row}))
    print(summary)
    seal(R/"scores.json",dict(summary=summary,details=details))
if __name__=="__main__":
    s,p=protocol()
    if sys.argv[1]=="run":run(s,p)
    grade(s,p)
