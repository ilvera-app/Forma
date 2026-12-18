from evaluation.experience_general import *
from discovery.reliability import Partner
from evaluation.consequence_trial import library,LIB
R=D/"confirm"
G=P/"confirm"
def design():
    path=R/"protocol.json"
    files=[sha(q)for q in [__file__,P/"partner.pt",D/"partner.json",HOME/"discovery/reliability.py",D/"general-design.json",
        HOME/"evaluation/shared_world.py",HOME/"evaluation/consequence_trial.py"]]
    if not path.exists():
        seal(path,dict(files=files,jobs=dict(original=protocol()["jobs"]["original"],
            **{name:[[k,secrets.randbits(51)+(1<<58)]for k in DOMAINS for _ in range(256)]for name in ("replica","independent","alternate")},
            operations=[[k,secrets.randbits(51)+(1<<58)]for k in sorted(LIB)for _ in range(32)]),
            goal="Frozen calibrated model vs previous neural. Combined two fresh panels, >5 points and no family loss. Report separate NumPy unsigned operations with no valid task counted separately."))
    s=read(path)
    require(s["files"]==files,"versions")
    return s
def restore_partner():
    m=Partner()
    require(sha(P/"partner.pt")==read(D/"partner.json")["sha"],"changed")
    m.load_state_dict(torch.load(P/"partner.pt",map_location="cpu",weights_only=True))
    return m.eval()
def samples(tag,jobs):
    for j in jobs:
        case0=library(*j)if tag=="operations"else packet(tag,j)
        if case0 is not None:yield j,case0
@torch.inference_mode()
def run(s):
    torch.set_num_threads(2)
    m=restore_partner()
    out={}
    for tag,jobs in s["jobs"].items():
        data=list(map(np.stack,zip(*(v[0]for j,v in samples(tag,jobs)))))
        require(not (data[0][:,:,None]==data[3][:,None]).all(3).any(),"query exposed")
        results={"joint":[],"encoder":[],"combined":[]}
        for i in range(0,len(data[0]),32):
            x,z,r,q=[torch.tensor(t[i:i+32],dtype=torch.float32)for t in data]
            info,v,p=m.measures(x,z,r,q)
            w=m.select(info)
            for name,val,eff in [("joint",p[:,:,0],v[:,:,:,0]),("encoder",p[:,:,1],v[:,:,:,1]),
                 ("combined",(w[:,None]*p).sum(-1),(w[:,None,None]*v).sum(-1))]:
                results[name].extend(encode(int(j),a.numpy())for j,a in zip(val.argmax(1),eff))
        out[tag]=results
        print(tag,flush=True)
    seal(R/"lock.json",dict(version=key(s),answers=seal(G/"answers.json",out)))
def grade(s):
    require(read(R/"lock.json")==dict(version=key(s),answers=sha(G/"answers.json")),"lock")
    report={}
    differences=[]
    for tag,arms in read(G/"answers.json").items():
        truth=[(j,v[1])for j,v in samples(tag,s["jobs"][tag])]
        results={}
        hits={}
        for name,rows in arms.items():
            ok=np.array([int(y[j].all())for (j,_),(_,(z,y))in zip(rows,truth,strict=True)])
            hits[name]=ok
            results[name]=dict(total=int(ok.sum()),n=len(ok),omitted=len(s["jobs"][tag])-len(ok),
                domains={k:int(sum(v for v,((w,_),_)in zip(ok,truth)if w==k))for k in sorted({j[0]for j,_ in truth})})
        report[tag]=results
        print(tag,len(truth),{k:v["total"]for k,v in results.items()})
        if tag in ("replica","independent"):differences.extend(hits["combined"]-hits["joint"])
    diff=np.array(differences)
    ci=np.quantile(np.random.default_rng(8731).choice(diff,(5000,len(diff))).mean(1),[.025,.975])
    report["paired"]=dict(delta=float(diff.mean()),ci=ci.tolist(),wins=int((diff>0).sum()),losses=int((diff<0).sum()))
    print(report["paired"])
    seal(R/"scores.json",report)
if __name__=="__main__":
    s=design()
    if sys.argv[1]=="run":run(s)
    grade(s)
