"""Reuse the frozen neural world model. Infer a distribution over states, then evaluate each jointly."""
import torch,numpy as np,itertools
from .relation_bank import features,local,normalize
from .relation_learn import Refine,D,P
from .concept_joint import load_joint
from .concept_policy import form,read_logits
from forma.paths import read,sha,require

STATES=np.array(list(itertools.product([-1.,1.],repeat=8)))

def load(epoch):
    stage=P/f"stage-{epoch}.pt"
    require(sha(stage)==next(r["sha"]for r in read(D/"training.json")["log"]if r["epoch"]==epoch),"changed")
    model=Refine()
    model.load_state_dict(torch.load(stage,map_location="cpu",weights_only=True))
    return model.eval()

def feasible(x,z,q):
    # Every exact linear identity in the observations is a provisional constraint.
    a=np.c_[x,np.ones(len(x)),z]
    _,s,r=np.linalg.svd(a,full_matrices=False)
    null=r[s<1e-7].T
    if not null.size:return np.ones((len(q),len(STATES)),bool)
    error=(np.c_[q,np.ones(len(q))]@null[:-8])[:,None]+(STATES@null[-8:])[None]
    valid=np.max(abs(error),axis=2)<1e-6
    valid[~valid.any(1)]=True
    return valid

def forecast(logits,allowed,values):
    posterior=normalize(.5*logits@STATES.T+np.where(allowed,0.,-50.),1)
    return posterior@values,STATES[posterior.argmax(1)]

class Relational:
    def __init__(self):
        self.base=load_joint()
        self.heads={i:load(i)for i in [0,1,4,16]}

    @torch.inference_mode()
    def batch(self,data):
        inputs=list(map(lambda a:torch.tensor(a,dtype=torch.float32),data))
        x,z,r,q=inputs
        effect,pipe,direct,combo,_=self.base.predict(x,z,r,q)
        grid=torch.tensor(STATES,dtype=torch.float32).repeat(len(x),1,1)
        rating=read_logits(self.base,form(self.base,z,r),grid).sigmoid().numpy()
        logits=effect.numpy()
        rows=[]
        for i,(a,b,c,u)in enumerate(zip(*data)):
            f=features(a,b,u,np.tanh(logits[i]/2))
            sparse=(local(b,c,STATES)[0]+1)/2
            values=(.75*sparse+.25*rating[i]).prod(1)
            mask=feasible(a,b,u)
            row={}
            for name,v in [("base",combo),("chain",pipe),("direct",direct)]:
                row[name]=v[i].sigmoid().prod(1).numpy(),np.where(logits[i]>0,1,-1)
            row["base_grid"]=forecast(logits[i],mask,values)
            row["fixed"]=forecast(2*np.arctanh(np.clip(f[:,:,:4].mean(2),-.995,.995)),mask,values)
            t=torch.tensor(f,dtype=torch.float32)
            for step,head in self.heads.items():
                scores=head(t).numpy()
                row[str(step)]=forecast(scores,mask,values)
                if step==16:
                    row["no_constraints"]=forecast(scores,np.ones_like(mask),values)
                    row["neural_goal"]=forecast(scores,mask,rating[i].prod(1))
                    row["blend"]=(.8*row["16"][0]+.2*row["base"][0],row["16"][1])
            rows.append(row)
        return rows
