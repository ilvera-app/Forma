"""Offline test of realized feature geometry. No queried outcome or program enumeration."""
from evaluation.adaptive_basis_transfer import load,sample,torch,D,P
from discovery.learning_engine import LearningEngine
from forma.paths import *
import secrets

@torch.inference_mode()
def measure(net,x,z,q):
    # Project onto the constant, linear and pairwise subspace of a small test cube.
    u=q[:,:,:8].double()
    a,b=torch.triu_indices(8,8,1)
    small=torch.cat([torch.ones_like(u[:,:,:1]),u,u[:,:,a]*u[:,:,b]],2)
    _,features=net(x,z,q,trace=True)
    _,other=net(x,z.roll(1,0),q,trace=True)
    results=[]
    for stage,(value,swapped)in enumerate(zip(features,other)):
        v=value[:,:,x.size(1):].double()
        delta=v-swapped[:,:,x.size(1):].double()
        centered=v-v.mean(2,keepdim=True)
        residual=v-small[:,None]@(small[:,None].mT@v/v.size(2))
        variation=float(centered.square().sum())
        results.append(dict(stage=stage+1,
           fraction_beyond_quadratic=float(residual.square().sum())/max(variation,1e-12),
           changes_with_observations=float(delta.abs().mean()),
           variable_axes=int((centered.std(2)>1e-3).sum()),axes=net.layers[0].width*len(x)*z.size(2)))
    return results

def run():
    torch.set_num_threads(2)
    f=D/"geometry-plan.json"
    if not f.exists():seal(f,dict(seed=secrets.randbits(51)+(1<<59),owner=sha(__file__)))
    s=read(f)
    require(s["owner"]==sha(__file__),"version")
    records=read(D/"lifetime/log.json")
    path=P/"lifetime/stage-7.pt"
    require(sha(path)==records[-1]["snapshot"],"training")
    models=dict(random=load("grow",0).net,adaptive=load("adaptive").net,
                fixed=load("fixed").net,lifetime=LearningEngine(path).teacher)
    out={}
    for i,group in enumerate(("relay","path","composite","shuffle")):
        x,z,_,_=sample(group,s["seed"]+i)
        x,z=x[:4],z[:4]
        q=x[:,:1].expand(-1,256,-1).clone()
        q[:,:,:8]=((torch.arange(256)[:,None]>>torch.arange(8))&1)*2.-1
        out[group]={k:measure(m,x,z,q)for k,m in models.items()}
        print(group,{k:round(s[-1]["fraction_beyond_quadratic"],3)for k,s in out[group].items()})
    seal(D/"geometry.json",out)
if __name__=="__main__":run()
