"""Post-score ablation on development data. No parameter updates."""
from evaluation.growth_learning import load
from discovery.role_space import Roles,vectors,np
from discovery.structural_growth import features
from discovery.constrained_fit import Constrained
from forma.paths import *
import time,warnings
D=HOME/"results/inquest-v1"
F=STATE/"inquest-v1"
def compare():
    hold=load("growth","fresh")
    model=Roles.restore(read(F/"roles-2126.json"))
    previous=Constrained.restore(STATE/"structural-v1/restart/constrained-5.npz")
    rng=np.random.default_rng(411)
    gates={"full":lambda k:True,"no_structure":lambda k:not k.startswith(("tree ","joint ","uses ","share ","flow ","unused ")),
           "no_binding":lambda k:not k.startswith(("uses ","share ","flow ","unused ")),
           "no_trace":lambda k:not k.startswith(("hit ","pass ","fail ")),
           "structure_only":lambda k:k.startswith(("tree ","joint ","uses ","share ","flow ","unused "))}
    weights={name:np.zeros_like(model.weights)for name in gates}
    for k,i in model.vocab.items():
        for name,fn in gates.items():
            if fn(k):weights[name][i]=model.weights[i]
    weights["shuffled"]=rng.permutation(model.weights)
    start=time.perf_counter()
    a=[np.argsort(-previous.rank(features(r["source"],r["baseline"],r["actions"])),kind="stable")[:5].tolist()for r in hold]
    prior=time.perf_counter()-start
    start=time.perf_counter()
    matrices=[model.matrix([list(vectors(r["source"],r["baseline"],r["actions"]))])for r in hold]
    b=[np.argsort(-(m@model.weights),kind="stable")[:5].tolist()for m in matrices]
    now=time.perf_counter()-start
    require(b==read(F/"roles.json")[-1]["picks"],"role replay")
    picks={name:[np.argsort(-(m@w),kind="stable")[:5].tolist()for m in matrices]for name,w in weights.items()}
    picks["prior"]=a
    out={}
    for name,p in picks.items():
        hits=[[int(bool(r["outcomes"][i]and all(r["outcomes"][i])))for i in ids]for r,ids in zip(hold,p,strict=True)]
        out[name]=dict(first=sum(v[0]for v in hits if v),five=sum(any(v)for v in hits))
    print(out,prior,now)
    seal(D/"ablation.json",dict(scores=out,version=sha(__file__)))
if __name__=="__main__":
    warnings.simplefilter("ignore")
    compare()
