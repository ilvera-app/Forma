"""Index procedures by relations between their effects. No state labels appear at query time."""
import random,time
import numpy as np
from collections import defaultdict
from .paths import require,key


def advance(t,x):
    q=0
    for j in x:q=t[q][j]
    return q


def access(t):
    reached={0:()}
    order=[0]
    for i in order:
        for j,q in enumerate(t[i]):
            if q not in reached:
                reached[q]=reached[i]+(j,)
                order.append(q)
    return reached


def partition(values):
    # First occurrence position is invariant under every renaming of a state.
    seen={}
    return bytes(seen.setdefault(x,j) for j,x in enumerate(values))


def signatures(matrix,cols):
    x=matrix[:,cols]
    return np.argmax(x[:,:,None]==x[:,None,:],axis=2).astype(np.uint8)


def columns(training,count,learned):
    # Select high-discrimination projections using the library only.
    rng=random.Random(437619)
    sample=training[rng.sample(range(len(training)),min(len(training),768))]
    chosen=[]
    usage=np.zeros(sample.shape[1])
    for _ in range(count):
        options=[rng.sample(range(sample.shape[1]),10) for j in range(10)]
        if learned:
            def quality(ids):
                sig=signatures(sample,ids)
                freq=np.unique(sig.view('V10').ravel(),return_counts=True)[1]
                return (np.log1p(np.sum(freq*freq)-len(sample))+.08*usage[ids].sum())
            best=min(options,key=quality)
        else:best=options[0]
        chosen.append(best)
        usage[best]+=1
    return chosen


class Index:
    def __init__(self,archive,prefix,suffix,mode,budget=128):
        self.archive=archive
        self.mode=mode
        self.prefix=prefix
        self.suffix=suffix
        self.budget=budget
        self.catalog=[]
        self.buckets=[]
        table=np.asarray(archive,dtype=np.uint8)
        rows=np.arange(len(table))
        landmarks=[]
        for x in prefix:
            q=np.zeros(len(table),dtype=np.int32)
            for a in x:q=table[rows,q,a]
            landmarks.append(q)
        matrix=np.stack(landmarks,axis=1)
        if mode=="scan":
            # Optimized exact full-library filter. Every observed equality required by the
            # procedure must hold. Precompile one representative per path for each row.
            seen=np.full(table.shape[:2],255,dtype=np.uint8)
            self.reps=matrix.copy()
            for j in range(matrix.shape[1]):
                r=matrix[:,j]
                seen[rows,r]=np.minimum(seen[rows,r],j)
                self.reps[:,j]=seen[rows,r]
        else:
            self.catalog=columns(matrix,6,mode!="random")
            for ids in self.catalog:
                h=defaultdict(list)
                for i,row in enumerate(signatures(matrix,ids)):
                    h[row.tobytes()].append(i)
                self.buckets.append(dict(h))

    def search(self,signals):
        if self.mode=="scan":
            x=np.asarray(signals,dtype=np.uint32)
            # No per-program Python loop on the full-scan path.
            hit=np.flatnonzero((x[self.reps]==x).all(axis=1)).tolist()
            return hit,len(self.archive),len(self.archive)
        # Probe shortest posting lists first. Never enumerate a large bucket just to count it.
        bins=[]
        for ids,h in zip(self.catalog,self.buckets):
            code=partition(signals[i]for i in ids)
            bins.append(h.get(code,()))
        votes={}
        visited=0
        for bucket in sorted(bins,key=len):
            for i in bucket[:max(0,self.budget-visited)]:
                votes[i]=votes.get(i,0)+1
                visited+=1
        return sorted(votes,key=lambda i:(-votes[i],i)),len(votes),visited

    def answer(self,labels,ask):
        started=time.perf_counter_ns()
        require(len(labels)==len(self.prefix)*len(self.suffix),"Missing evidence")
        k=len(self.suffix)
        # Equal responses on every continuation yield a noisy state fingerprint.
        signals=[sum(y<<(3*i) for i,y in enumerate(labels[j:j+k]))for j in range(0,len(labels),k)]
        order,touched,visited=self.search(signals)
        fits=[]
        tried=0
        for i in order:
            t=self.archive[i]
            tried+=1
            outputs=[None]*len(t)
            good=True
            for j,p in enumerate(self.prefix):
                q=advance(t,p)
                for r,z in enumerate(self.suffix):
                    v=q
                    for a in z:v=t[v][a]
                    y=labels[j*k+r]
                    if outputs[v] is not None and outputs[v]!=y:
                        good=False
                        break
                    outputs[v]=y
                if not good:break
            if good:fits.append((i,outputs))
        # Never choose arbitrarily between compatible models.
        choice=None
        output=None
        probes=[]
        if len(fits)==1:
            i,values=fits[0]
            paths=access(self.archive[i])
            if values.count(None)<=8:
                for q,v in enumerate(values):
                    if v is None:
                        path=paths[q]
                        values[q]=ask(path)
                        probes.append((path,values[q]))
                choice=i
                output=values
        return dict(index=choice,output=output,touched=touched,visited=visited,verified=tried,
                    probes=probes,consistent=len(fits),ns=time.perf_counter_ns()-started)


def compile_archive(archive,prefix,suffix,mode):
    t=time.perf_counter_ns()
    model=Index(archive,prefix,suffix,mode)
    return model,dict(build=time.perf_counter_ns()-t,projections=model.catalog,
                      postings=sum(sum(len(b)for b in h.values())for h in model.buckets),
                      size=len(archive))
