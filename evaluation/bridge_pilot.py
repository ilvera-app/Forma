from .bridge_data import train,queries,observe
from discovery.endpoint_bridge import fit_bridge,torch
from evaluation.terminal_fit import tensors
import numpy as np,time
if __name__=="__main__":
    torch.set_num_threads(2)
    envs=[(k,i+7411)for k in ["counter","mixer","tally","rotation"]for i in range(4)]
    raw=[train(k,i,320,704)for k,i in envs]
    start=time.monotonic()
    m=fit_bridge(*map(tensors,zip(*raw)))
    print("seconds",time.monotonic()-start)
    with torch.no_grad():
        for t in (1,12):
            q=[queries(i,160,t)for k,i in envs]
            x,a=tensors(q)
            y=m(2*x-1,2*a-1)
            truth=np.stack([observe(k,i,*args)for (k,i),args in zip(envs,q)])
            print(t,(truth==y.numpy()).all(2).mean(1).round(3))
