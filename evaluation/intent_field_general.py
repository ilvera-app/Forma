"""Neural-only evaluation on the unchanged choices. No oracle probes."""
from evaluation.intent_field_trial import *
from evaluation.shared_score import protocol as previous,jobs as original,case,DOMAINS,neural,encode

def design():
    path=D/"general-design.json"
    files=[sha(__file__),sha(D/"design.json"),sha(HOME/"evaluation/shared_world.py")]
    if not path.exists():
        seal(path,dict(files=files,jobs=dict(original=list(original(previous())),fresh=[
            [k,secrets.randbits(51)]for k in DOMAINS for _ in range(256)]),
            primary="Metric direct and composed vs joint-2200 and 1019 fixed incumbent. No rollout search or query outcome."))
    s=read(path)
    require(s["files"]==files,"changed")
    return s
@torch.inference_mode()
def decide(m,x,z,r,q):
    # All demonstrated effects and both judgments are available in the fixed interface.
    effect=m.predict(x,z,z,q)
    composed=m.predict(z,r,r,torch.tanh(effect*.5))
    direct=m.predict(x,r,r,q)
    arms={}
    for k,v in [("composed",composed),("direct",direct)]:
        choice=v.sigmoid().prod(2).argmax(1)
        arms[k]=[encode(int(i),a.numpy())for i,a in zip(choice,effect)]
    return arms
def run(s):
    torch.set_num_threads(3)
    ms=models()
    old=load_joint()
    output={}
    for tag,jobs0 in s["jobs"].items():
        data=list(map(np.stack,zip(*(case(*j)[0]for j in jobs0))))
        out=dict(previous=neural(old,data))
        for i in range(0,len(jobs0),32):
            args=[torch.tensor(t[i:i+32],dtype=torch.float32)for t in data]
            for k in ("field","metric"):
                for name,rows in decide(ms[k],*args).items():
                    out.setdefault(k+"_"+name,[]).extend(rows)
        output[tag]=out
    seal(D/"general-lock.json",dict(protocol=key(s),answers=seal(P/"general.json",output)))
def grade(s):
    require(read(D/"general-lock.json")==dict(protocol=key(s),answers=sha(P/"general.json")),"lock")
    output=read(P/"general.json")
    report={}
    for tag,jobs0 in s["jobs"].items():
        truth=[case(*j)[1]for j in jobs0]
        report[tag]={}
        for name,rows in output[tag].items():
            hits=[int(y[j].all())for (j,_),(z,y)in zip(rows,truth,strict=True)]
            report[tag][name]=dict(total=sum(hits),worlds={k:sum(h for h,(w,_)in zip(hits,jobs0)if w==k)for k in DOMAINS})
        print(tag,{k:v["total"]for k,v in report[tag].items()})
    seal(D/"general.json",report)
if __name__=="__main__":
    s=design()
    if sys.argv[1]=="run":run(s)
    if sys.argv[1]!="design":grade(s)
