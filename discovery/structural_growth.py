"""Learn interactions between action and local structural changes with a frozen feature map."""
from .growth_rank import Relative
from .consequence_space import describe,targets,UTILITY,WIDTH,np
from .delta_rules import code,kind
from .delta_code import tokenize_line
from forma.paths import *
from collections import Counter
import re,keyword,functools

P=STATE/"structural-v1"
D=HOME/"results/structural-v1"
@functools.lru_cache(maxsize=16384)
def structure(text):
    ts=tokenize_line(text.strip()) if len(text)<512 else []
    if not ts:ts=re.findall(r"\w+|[^\w\s]",text)
    tags=tuple(kind(t)for t in ts)
    grams=Counter(tuple(tags[i:i+n])for n in [2,3]for i in range(len(tags)-n+1))
    names=Counter(t for t in ts if kind(t)=="@id")
    return ts,tags,grams,names

def features(src,baseline,ops,base=None):
    if base is None:base=describe(src,baseline,ops)
    if not ops:return np.empty((0,SIZE))
    lines=src.splitlines(keepends=True)
    offsets=np.cumsum([0]+list(map(len,lines))).tolist()
    global_names=Counter(re.findall(r"\b[A-Za-z_]\w*\b",src))
    contexts=[]
    for e in ops:
        k=e["line"]-1
        line=lines[k]
        i,j=e["lo"]-offsets[k],e["hi"]-offsets[k]
        sub=line[:i]+e["text"]+line[j:]
        old,ta,ga,na=structure(line)
        new,tb,gb,nb=structure(sub)
        add=nb-na
        rem=na-nb
        def count(g):return sum(max(v-1,0)for v in g.values())
        def occurrence(n):return sum(global_names[v]==1 for v in n)
        vals=[len(new)-len(old),len(gb-ga),len(ga-gb),count(gb)-count(ga),
              occurrence(add),occurrence(rem),len(add),len(rem),
              sum(global_names[v]==0 for v in add),sum(nb[v]>1 for v in add),
              sum(nb[v]==0 for v in rem),sum(v in na for v in add),len(set(new))-len(set(old)),
              len(set(tb))-len(set(ta)),int(ta==tb),len(new)-len(set(new)),len(old)-len(set(old))]
        for t in ["@num","@id","@str","(","[","None","True","False","not","==","<",">","-","+","%","*","/","//",".",":"]:
            vals.extend([ta.count(t),tb.count(t)-ta.count(t)])
        contexts.append(vals)
    ctx=np.tanh(np.asarray(contexts)*.8)
    return np.c_[base,ctx,np.tanh(np.c_[base[:,:30],ctx]@basis)]
basis=np.random.default_rng(411).normal(0,.52,(87,64))
SIZE=WIDTH+57+64
class Structural(Relative):
    def __init__(self):
        self.A=np.eye(SIZE)*2
        self.b=np.zeros((SIZE,3))
        self.w=np.zeros_like(self.b)
        self.w[1,2]=.12
        self.constraints=np.empty((0,SIZE))
        self.bound=np.empty(0)
        self.n=self.count=0
def encode(r):
    return features(r["source"],r["baseline"],r["actions"]),np.array([targets(r["baseline"][0],(a or [],bool(a)))for a in r["outcomes"]])
def train():
    from evaluation.growth_learning import load
    data=[r for r in load("practice","practice")if r["actions"]][:-48]
    data+=[r for r in load("later","later")if r["actions"]]
    require(len(data)==547,"practice only")
    examples=list(map(encode,data))
    m=Structural()
    prior=set()
    log=[]
    start=0
    for j,k in enumerate([0,8,32,96,282,414,547]):
        if j:
            m=Structural.restore(P/f"model-{j-1}.npz")
            for x,y in examples[start:k]:m.observe(x,y)
            m.consolidate()
        wins={i for i,(x,y)in enumerate(examples[:k])if y[m.rank(x).argmax(),2]}
        for i in sorted(wins-prior):m.protect(*examples[i])
        record=dict(n=k,wins=len(wins),lost=len(prior-wins),protected=m.count,sha=m.store(P/f"model-{j}.npz"))
        prior=wins
        start=k
        log.append(record)
        print(k,len(wins),record["lost"])
    seal(D/"fit.json",dict(files=[sha(__file__),sha(HOME/"discovery/growth_rank.py")],log=log))
def restore(j=6):
    f=P/f"model-{j}.npz"
    require(sha(f)==read(D/"fit.json")["log"][j]["sha"],"model")
    return Structural.restore(f)
if __name__=="__main__":train()
