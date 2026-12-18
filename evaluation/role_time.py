"""Time cold and warm rankings. Assert equality for changed weights and visits."""
from discovery.role_session import Session,Roles,vectors,np
from evaluation.growth_learning import load
from discovery.structural_growth import features
from discovery.constrained_fit import Constrained
from forma.paths import *
import warnings,time
if __name__=="__main__":
    warnings.simplefilter("ignore")
    hold=load("growth","fresh")
    path=STATE/"inquest-v1"
    m,n=[Roles.restore(read(path/"retained"/f"roles-{i}.json"))for i in (2126,1336)]
    prev=Constrained.restore(STATE/"structural-v1/restart/constrained-5.npz")
    sessions=[Session()for r in hold]
    def data(i,flip=False):
        r=hold[i]
        bits,hits=r["baseline"]
        return r["source"],([1-v for v in bits]if flip else bits,hits),r["actions"]
    def measure(f):
        t=time.perf_counter()
        values=[f(i)for i in range(len(hold))]
        return time.perf_counter()-t,values
    prior,_=measure(lambda i:prev.rank(features(*data(i))))
    cold,x=measure(lambda i:sessions[i].score(m,*data(i)))
    hot,y=measure(lambda i:sessions[i].score(n,*data(i,True)))
    for i in range(len(hold)):
        for v,flip,model in [(x[i],False,m),(y[i],True,n)]:
            check=model.score(list(vectors(*data(i,flip))))
            require(np.array_equal(check,v),"cache changed score")
    print(prior,cold,hot)
    save(HOME/"results/inquest-v1/timing.json",dict(version=sha(HOME/"discovery/role_session.py"),n=len(hold),prior=prior,cold=cold,reuse=hot))
