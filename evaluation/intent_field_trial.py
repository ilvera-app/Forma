"""Fixed comparisons. No test-time search, teacher calls, updates or scoring feedback."""
from evaluation.field_neural_train import P,D
from discovery.intent_field import Field,torch
from discovery.intent_metric import Metric
from discovery.concept_joint import load_joint
from evaluation.intent_worlds import problem,vision
from forma.paths import *
import numpy as np,secrets,sys
NAMES=["delivery","booking","power","stock","route","shift","toggle","handwriting"]
def spec():
    path=D/"design.json"
    files={f:sha(HOME/f)for f in ["discovery/intent_field.py","discovery/intent_metric.py","evaluation/intent_worlds.py",
                "evaluation/intent_field_trial.py","evaluation/field_neural_train.py","evaluation/metric_neural_train.py"]}
    if not path.exists():
        seal(path,dict(files=files,seeds={k:[secrets.randbits(51)for _ in range(192)]for k in NAMES},
            primary="Metric vs Field, previous joint and quadratic ridge on seven workflows with 16 reviewed cases. "
                    "Primary change measure is balanced accuracy of whether an intervention changes the outcome. "
                    "Require improvement on causal and outcome measures, at least 5 points each vs strongest control and no domain loss. "
                    "Report handwriting separately. Every model trained on independent random practice only."))
    s=read(path)
    require(files==s["files"],"version")
    return s
def weights(folder,n,cls):
    f=P/folder/f"{n}.pt"
    require(sha(f)==read(D/folder/f"{n}.json")["sha"],"checkpoint")
    m=cls()
    m.load_state_dict(torch.load(f,map_location="cpu",weights_only=True))
    return m.eval()
def models():
    return dict(cold=weights("",0,Field),early=weights("",400,Field),middle=weights("",1400,Field),
                field=weights("",5200,Field),metric_early=weights("metric",400,Metric),
                metric_mid=weights("metric",1400,Metric),metric=weights("metric",3000,Metric))
def ridge(x,y,q):
    gram=lambda a,b:(1+(a@b.transpose(1,2))/a.shape[-1])**2
    return (gram(q,x)@torch.linalg.solve(gram(x,x)+.15*torch.eye(x.shape[1]),y[:,:,None])).squeeze(2)
def sign(a):return torch.where(a>0,1,-1).tolist()
@torch.no_grad()
def infer(ms,old,x,o,y,q):
    out={}
    for count in (4,8,16,32):
        f=y.clone()
        f[:,count:]=0
        data={k:m(x,o,f,q)for k,m in ms.items()if count==16 or k in ("metric","field")}
        data.update(previous=old(x[:,:count],y[:,:count],q),ridge=ridge(x[:,:count],y[:,:count],q))
        if count==16:
            for tag,m in (("metric",ms["metric"]),("field",ms["field"])):
                data[tag+"_reversed"]=m(x,o,-f,q)
                data[tag+"_device_flip"]=m(x,-o,f,q)
                data[tag+"_no_device"]=m(x,torch.zeros_like(o),f,q)
                data[tag+"_no_review"]=m(x,o,torch.zeros_like(f),q)
                data[tag+"_shuffled"]=m(x,o,f.roll(1,0),q)
        out[str(count)]={k:sign(v)for k,v in data.items()}
    return out
def panel(name,seeds,part):
    cases=[(vision(j)if name=="handwriting"else problem(name,j))[part]for j in seeds]
    return [torch.tensor(np.stack(v),dtype=torch.float32)for v in zip(*cases)]
def run(s):
    torch.set_num_threads(3)
    ms=models()
    old=load_joint()
    output={}
    for k,jobs in s["seeds"].items():
        output[k]=infer(ms,old,*panel(k,jobs,0))
    seal(D/"lock.json",dict(protocol=key(s),answers=seal(P/"answers.json",output),
         models={str(p.relative_to(P)):sha(p)for p in P.rglob("*.pt")}))
def scores(pred,y,wrong,vision=False):
    a=np.asarray(pred)
    pos=y>0
    hit=a==y
    f=wrong!=y
    result=dict(accuracy=hit.mean(),balanced=.5*(hit[pos].mean()+hit[~pos].mean()),when_wrong=hit[f].mean(),exact=hit.all(1).mean())
    if not vision:
        diff=lambda z:z[:,8:]-z[:,:8]
        change=diff(y)!=0
        eq=diff(y)==diff(a)
        result.update(change_rate=change.mean(),direction=eq[change].mean(),stable=eq[~change].mean(),
                      balanced_change=.5*((diff(a)[change]!=0).mean()+eq[~change].mean()))
    return {k:round(float(v),5)for k,v in result.items()}
def grade(s):
    lock=read(D/"lock.json")
    require(lock["protocol"]==key(s)and lock["answers"]==sha(P/"answers.json"),"locked")
    ans=read(P/"answers.json")
    stats={}
    for name,jobs in s["seeds"].items():
        y,o=map(np.asarray,panel(name,jobs,1))
        stats[name]={n:{k:scores(v,y,o,name=="handwriting")for k,v in ds.items()}for n,ds in ans[name].items()}
        stats[name]["16"]["copy"]=scores(o,y,o,name=="handwriting")
    merged={}
    for n,ds in stats["delivery"].items():
        merged[n]={k:{metric:round(float(np.mean([stats[name][n][k][metric]for name in NAMES[:-1]])),5)
            for metric in row}for k,row in ds.items()}
    seal(D/"scores.json",dict(macro=merged,by_world=stats))
    for k,v in merged["16"].items():print(k,v["balanced"],v["balanced_change"],v["direction"],v["when_wrong"],stats["handwriting"]["16"][k]["balanced"])
if __name__=="__main__":
    s=spec()
    if sys.argv[1]=="run":run(s)
    if sys.argv[1]!="design":grade(s)
