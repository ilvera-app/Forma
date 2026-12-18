"""Additional non-learned comparisons. No test outcome is used to infer a route."""
from score import *
import time,statistics
rows=read()
X,Y,S,J,L=build(rows)
changed=(1-X[:,:,21]).astype(int)
test=J>=8
varied=Y[:,0]!=Y[:,1]
both=changed.all(1)
print('All eligible changed answers have an altered helper?',bool(np.all(Y<=changed)))
for k in (1,4,8):
    n=0;bad=0;pred=np.empty(Y.shape,float)
    for s in range(len(rows)):
        hist=(J<k)&(S==s)
        for actual in [0,1]:
            # If output changed, any source equal to the original is incompatible.
            possible=~((changed[hist]==0)&(Y[hist,actual,None]==1)).any(0)
            if possible.sum()==1:
                n+=1;bad+=int(not possible[actual])
            pred[S==s,actual]=changed[S==s]@(possible/max(possible.sum(),1))
    print('k, resolved, wrong, total worlds',k,n,bad,2*len(rows))
    for label,mask in [('all',test),('different',test&varied),('both',test&both)]:
        print(label,'Brier',round(float(((pred[mask]-Y[mask])**2).mean()),6),'accuracy',round(float(np.where(pred[mask]==.5,.5,(pred[mask]>.5)==Y[mask]).mean()),6))
# Diagnosing the output cache only. Time two strategies for selecting a new branch among precomputed outcomes.
A=Y[test].copy(); sites=S[test]
ids=[np.flatnonzero(sites==i) for i in range(len(rows))]
base=A[:,0].copy()
def benchmark(size):
    queries=[np.arange(q,q+size)%len(rows) for q in range(0,len(rows),max(1,len(rows)//50))]
    local=[];full=[]
    for qs in queries:
        t=time.perf_counter_ns()
        out=base.copy()
        for q in qs:out[ids[q]]=A[ids[q],1]
        local.append(time.perf_counter_ns()-t)
        t=time.perf_counter_ns()
        wire=np.zeros(len(rows),int);wire[qs]=1
        ref=A[np.arange(len(A)),wire[sites]]
        full.append(time.perf_counter_ns()-t)
        assert np.array_equal(ref,out)
    print('changed sites / local median us / full gather median us',size,statistics.median(local)/1000,statistics.median(full)/1000)
for size in [1,10,100,len(rows)]:benchmark(size)
