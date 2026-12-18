from evaluation.intent_field_trial import *
from discovery.consequence_gate import Gate,Forecast,Coupled
from evaluation.coupled_owner import make,WORLDS
from discovery.consequence_rollout import Process
from discovery.moment_mind import Moments
R=D/"coupled-trial"
F=P/"coupled-trial"
def design():
    hashes=[sha(p)for p in [__file__,HOME/"evaluation/coupled_owner.py",HOME/"discovery/consequence_rollout.py",
        HOME/"discovery/coupled_field.py",HOME/"discovery/consequence_gate.py",HOME/"evaluation/feedback_fit.py",HOME/"discovery/intent_metric.py",P/"moments/1800.pt",P/"metric/3000.pt"]]
    if not (R/"design.json").exists():
        seal(R/"design.json",dict(files=hashes,seeds={k:[secrets.randbits(51)for _ in range(48)]for k in WORLDS},
            primary="Adaptive must improve macro exact state by 5 points and exceed controls on the new domains. Exact state after 12 steps vs prior neural model using identical evidence and feedback. "
                "Report paired effects, goal accuracy, and all domains. No search or feedback from test steps."))
    s=read(R/"design.json")
    require(hashes==s["files"],"version")
    return s
class Prior:
    def __init__(self):self.m=load_joint()
    def __call__(self,x,o,f,q):return self.m(x,f,q)
    def predict(self,x,o,f,q):
        b,n,c=f.shape
        y=self(x.repeat_interleave(c,0),None,f.transpose(1,2).reshape(b*c,n),q.repeat_interleave(c,0))
        return y.view(b,c,-1).transpose(1,2)
def batch(k,jobs,part):
    return [torch.tensor(np.stack(t),dtype=torch.float32)for t in zip(*(make(k,j)[part]for j in jobs))]
def pack(z):
    return ((z>0).long()@(1<<torch.arange(6))).numpy()
@torch.no_grad()
def run(s):
    torch.set_num_threads(3)
    g=weights("metric",3000,Metric)
    c=weights("coupled",2400,Coupled)
    net=Forecast(g,c,weights("gate",500,Gate))
    old=Prior()
    models=dict(prior=Process(old,old),metric=Process(g,g),coupled=Process(c,g),adaptive=Process(net,g))
    answers={}
    for name,jobs in s["seeds"].items():
        chunks=[]
        for i in range(0,len(jobs),10):
            data=batch(name,jobs[i:i+10],0)
            out={}
            for arm,net in models.items():
                states,y=net.infer(*data)
                out[arm]=(pack(states),y.sign().numpy())
            chunks.append(out)
        answers[name]={k:[np.concatenate(t).tolist()for t in zip(*(o[k]for o in chunks))]for k in models}
        print(name,flush=True)
    seal(R/"lock.json",dict(version=key(s),answers=seal(F/"pred.json",answers),weights=[sha(P/t)for t in ("coupled/2400.pt","gate/500.pt")]))
def grade(s):
    require(read(R/"lock.json")==dict(version=key(s),answers=sha(F/"pred.json"),weights=[sha(P/t)for t in ("coupled/2400.pt","gate/500.pt")]),"lock")
    output=read(F/"pred.json")
    report={}
    for name,jobs in s["seeds"].items():
        actual,goal,broken=batch(name,jobs,1)
        truth=pack(actual)
        goal=goal.numpy()
        change=truth[:,:16]!=truth[:,16:]
        report[name]={}
        for tag,(a,y)in output[name].items():
            hit=np.asarray(a)==truth
            both=hit[:,:16]&hit[:,16:]
            correct=np.asarray(y)==goal
            report[name][tag]=dict(exact=hit.mean((0,1)).tolist(),goal=correct.mean((0,1)).tolist(),
                  all_steps=float(hit.all(2).mean()),pair_changed=float(both[change].mean())if change.any()else None,
                  changed=int(change.sum()),device_exact=float((pack(broken)==truth).mean()))
    averages={tag:{k:np.mean([report[w][tag][k]for w in WORLDS],axis=0).tolist()for k in ["exact","goal","all_steps","pair_changed","device_exact"]}for tag in output[name]}
    print({k:[v["exact"][0],v["exact"][-1],v["goal"][-1],v["all_steps"],v["pair_changed"]]for k,v in averages.items()})
    seal(R/"scores.json",dict(worlds=report,macro=averages))
if __name__=="__main__":
    s=design()
    if sys.argv[1]=="run":run(s)
    if sys.argv[1]!="design":grade(s)
