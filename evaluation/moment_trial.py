"""Independent replication for lifted tensors and paired contrasts."""
from evaluation.intent_field_trial import *
from discovery.moment_mind import Moments
from evaluation import intent_worlds
import secrets
R=D/"moments"
F=P/"moments"
def plan():
    files=[sha(__file__),sha(HOME/"discovery/moment_mind.py"),sha(D/"design.json"),sha(R/"train.json")]
    if not (R/"design.json").exists():
        seal(R/"design.json",dict(files=files,seeds={k:[secrets.randbits(51)for _ in range(256)]for k in NAMES},
            goal="Test new weights with no change to 16 reviewed inputs. Report all domains, macro excluding toggle, plus 32. Require >5 points vs previous and no domain loss on both causal and outcome metrics."))
    s=read(R/"design.json")
    require(files==s["files"],"version")
    return s
@torch.inference_mode()
def run(s):
    torch.set_num_threads(3)
    old=load_joint()
    metric=weights("metric",3000,Metric)
    ms={str(j):weights("moments",j,Moments)for j in [400,900,1400,1800]}
    out={}
    for k,jobs in s["seeds"].items():
        x,o,y,q=panel(k,jobs,0)
        out[k]={}
        for n in (16,32):
            a,b=x[:,:n],y[:,:n]
            def trial(m,t=b):
                return torch.cat([m(v,torch.zeros_like(w),w,z)for v,w,z in zip(a.split(24),t.split(24),q.split(24))])
            res={tag:trial(m)for tag,m in ms.items()if tag=="1800"or n==16}
            res.update(previous=old(a,b,q),ridge=ridge(a,b,q),metric=metric(a,o[:,:n],b,q))
            if n==16:
                res["shuffled"]=trial(ms["1800"],b.roll(1,0))
                res["reverse"]=trial(ms["1800"],-b)
            out[k][str(n)]={tag:sign(v)for tag,v in res.items()}
    seal(R/"lock.json",dict(pred=seal(F/"out.json",out),design=key(s)))
def grade(s):
    require(read(R/"lock.json")==dict(pred=sha(F/"out.json"),design=key(s)),"lock")
    out=read(F/"out.json")
    tables={}
    for k,jobs in s["seeds"].items():
        y,o=map(np.asarray,panel(k,jobs,1))
        tables[k]={n:{tag:scores(v,y,o,k=="handwriting")for tag,v in vals.items()}for n,vals in out[k].items()}
    report={}
    for n,vals in tables["power"].items():
        report[n]={}
        for tag in vals:
            stats={k:round(float(np.mean([tables[w][n][tag][k]for w in NAMES[:-1]])),5)for k in vals[tag]}
            stats.update(no_toggle=round(float(np.mean([tables[w][n][tag]["balanced"]for w in NAMES[:-2]])),5),
                         vision=tables["handwriting"][n][tag]["balanced"])
            report[n][tag]=stats
            print(n,tag,*[stats[k]for k in ("balanced","balanced_change","direction","when_wrong","no_toggle","vision")])
    seal(R/"scores.json",dict(macro=report,by_world=tables))
if __name__=="__main__":
    s=plan()
    if sys.argv[1]!="design":
        x,y=intent_worlds.digits()
        intent_worlds.digits=lambda:(x.reshape(len(x),16),y)
        if sys.argv[1]=="run":run(s)
        grade(s)
