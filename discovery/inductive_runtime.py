"""Frozen decision runtime for 12-input, 8-effect, two-judgment cases."""
from .inductive_model import Inductive,Evidence,STATES,torch,np
from .diverse_training import D,P
from forma.paths import read,sha,require

def restore(arm="decision",step=4):
    model=Inductive()
    if arm!="initial":
        path=P/f"{arm}-{step}.pt"
        require(sha(path)==read(D/f"round-{step}.json")[arm]["sha"],"changed estimator")
        model.load_state_dict(torch.load(path,weights_only=True,map_location="cpu"))
    return model.eval()

class Mind:
    def __init__(self,controls=False):
        self.builder=Evidence()
        self.heads={"decision":restore()}
        if controls:
            self.heads.update(initial=restore("initial"),state=restore("state"),
                             narrow=restore("narrow"),first=restore(step=1))
        self.controls=controls
    @torch.no_grad()
    def infer(self,data):
        t,mask,meta,goals,old=data
        arms={}
        for name,m in self.heads.items():
            score,energy,weight=m(*data)
            arms[name]=(score,energy)
        if self.controls:
            m=self.heads["decision"]
            for tag,index in [("no_algebra",8),("no_order",4)]:
                # A term is pooled if both replays agree. Remove that entire
                # term whenever the indicated family proposes a solution.
                changed=t.clone()
                changed[...,5]*=(meta[...,index]==0).float().unsqueeze(-1)
                arms[tag]=m(changed,mask,meta,goals,old)[:2]
            changed=t.clone()
            changed[...,2:5]=0
            arms["no_graph"]=m(changed,mask,meta,goals,old)[:2]
        return arms

    @torch.no_grad()
    def batch(self,x,z,r,q):
        require(x.shape[1:]==(32,12)and z.shape==(len(x),32,8)and
                r.shape==(len(x),32,2)and q.shape==(len(x),8,12),"dimensions")
        data=self.builder.build(x,z,r,q)
        arms=self.infer(data)
        results=[]
        for i in range(len(x)):
            answers={}
            for name,(rank,energy)in arms.items():
                choice=int(rank[i].argmax())
                states=STATES[energy[i].argmax(1).numpy()]
                answers[name]=(choice,states,rank[i].sigmoid().numpy())
            results.append((answers,data[2][i,0,[4,8]].int().tolist()))
        return results

    def choose(self,x,z,r,q):
        answers,_=self.batch(*(np.asarray(a)[None] for a in (x,z,r,q)))[0]
        j,states,scores=answers["decision"]
        return dict(index=j,estimated_effect=states[j].astype(int).tolist(),scores=scores.tolist())
if __name__=="__main__":
    from pathlib import Path
    import sys,json
    torch.set_num_threads(1)
    print(json.dumps(Mind().choose(**json.loads(Path(sys.argv[1]).read_bytes())),indent=2))
