"""Learn a sparse routing index over anonymous procedures. No test labels or filenames."""
from collections import defaultdict, Counter
import heapq,math,time
import numpy as np
from .paths import require


def signals(q,links=True):
    for w in q["tokens"]:yield 0,w
    for w in q["local"]:yield 1,w
    for w in q["keywords"]:yield 2,w
    if links:
        for i in q["peers"]:yield 3,i


class Associations:
    def __init__(self,docs):
        self.size=len(docs)
        self.edges=defaultdict(dict)
        self.used=Counter()
        self.length=[]
        for i,d in enumerate(docs):
            self.length.append(len(d["tokens"]))
            for w in d["tokens"]:self.edges[0,w][i]=1
            for w in d["params"]:self.edges[2,w][i]=1
            for j in d["links"]:
                self.edges[3,i][j]=1
                self.edges[3,j][i]=1
        self.calibration=defaultdict(Counter)
        self.total=Counter()

    def ingest(self,rows):
        for r in rows:
            i=r["target"]
            self.used[i]+=1
            for k in signals(r["q"]):
                if k[0]==1:continue
                bucket=self.edges[k]
                bucket[i]=bucket.get(i,0)+2
                if k[0]==3:
                    other=self.edges[3,i]
                    other[k[1]]=other.get(k[1],0)+2

    def bucket(self,k):
        return self.edges.get((0,k[1])if k[0]==1 else k,{})

    def category(self,kind,n,flags,i):
        return (kind,n.bit_length(),flags&1,min(4,(flags//2).bit_length()),
                min(4,self.used[i].bit_length()),min(3,self.length[i]//12))

    def train(self,rows):
        # Estimate future hit probability from separate development callers only.
        counts=self.calibration
        requests=Counter()
        for r in rows:
            i=r["target"]
            for k in signals(r["q"]):
                requests[k]+=1
                b=self.bucket(k)
                if i in b:counts[self.category(k[0],len(b),b[i],i)][1]+=1
        for k,freq in requests.items():
            b=self.bucket(k)
            for i,flags in b.items():
                counts[self.category(k[0],len(b),flags,i)][0]+=freq

    def weight(self,kind,n,flags,i):
        # Binomial shrinkage toward a uniform base rate for that posting list.
        hist=self.calibration.get(self.category(kind,n,flags,i),{})
        prior=(.08,.16,.28,.35)[kind]/max(n,1)
        if flags>=2:prior*=1+math.log2(1+flags//2)
        rate=(hist.get(1,0)+80*prior)/(hist.get(0,0)+80)
        return math.log1p(self.size*rate)*rate**.32

    def compile(self,mode,width=16):
        # Frozen and full use exactly the same scoring rule as compact.
        self.mode=mode
        self.width=width
        self.post={}
        self.nedges=0
        self.available=0
        for (kind,w),b in self.edges.items():
            if kind==3 and mode in ("no_links","lexical"):continue
            if not b:continue
            for tag in ([0,1] if kind==0 else [kind]):
                if mode=="lexical":
                    weights=[(i,math.log1p(self.size/len(b))*(1+tag)/math.sqrt(self.length[i]+4)) for i,v in b.items() if v&1]
                else:weights=[(i,self.weight(tag,len(b),v,i))for i,v in b.items()]
                if not weights:continue
                self.available+=len(weights)
                if mode=="arbitrary":weights=weights[:width]
                elif mode in ("compact","no_links","frozen"):
                    weights=heapq.nlargest(width,weights,key=lambda p:p[1])
                weights.sort(key=lambda t:(-t[1],t[0]))
                self.nedges+=len(weights)
                self.post[tag,w]=weights
        return self

    def query(self,q,method=None):
        method=method or self.mode
        lists=[self.post[k]for k in signals(q,method not in ("no_links","lexical")) if k in self.post]
        if method in ("compact","no_links","arbitrary","frozen"):
            lists.sort(key=lambda a:-a[0][1])
            lists=lists[:24]
        hits=sum(map(len,lists))
        if method=="scan":
            # Optimized dense accumulator. Vectorized top-k over the whole library.
            x=np.zeros(self.size)
            for a in lists:
                ids,weights=a
                x[ids]+=weights
            top=np.argpartition(-x,9)[:10]
            return sorted([int(i)for i in top if x[i]>0],key=lambda i:(-x[i],i)),self.size,sum(len(t[0]) for t in lists)
        scores={}
        for b in lists:
            for i,v in b:scores[i]=scores.get(i,0.)+v
        return heapq.nsmallest(10,scores,key=lambda i:(-scores[i],i)),len(scores),hits

    def vectorize(self):
        for k,b in self.post.items():
            self.post[k]=(np.array([i for i,v in b],dtype=np.int32),np.array([v for i,v in b]))
