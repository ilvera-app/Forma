"""Causal retention of executable structures. The output labels are always fitted anew."""
from collections import OrderedDict
import time,math
import numpy as np
from . import growing_language as g,extended_algebra as slow,translation_growth as ext
from .algebra_session import complete
from .revise_algebra import challenge
from .paths import key,require


def minimize(code):
    """Quotient by identical future outputs. Discard readout after validation."""
    t=code["delta"]
    colors=code["output"]
    while True:
        index={}
        nxt=[index.setdefault((colors[i],*(colors[q] for q in row)),len(index))for i,row in enumerate(t)]
        if len(set(colors))==len(index):break
        colors=nxt
    representatives=[nxt.index(i) for i in range(len(index))]
    reduced=tuple(tuple(nxt[q] for q in t[i]) for i in representatives)
    result,order=g.canonical_machine(list(zip(*reduced)))
    require(result is not None,"Unreachable quotient")
    return result


def initial(data):
    return tuple(sorted({tuple(map(tuple,t)) for t in data["tables"]} |
           {tuple(map(tuple,x["code"]["delta"])) for x in data["archive"] if x},key=lambda t:(len(t),t)))


def parts(data):
    parents={k for k,_,_ in data["links"]}
    return {t for t in initial(data) if key(t) not in parents}


class Predictor:
    """Online discounted ridge regression on past structure IDs. No machine targets, test scores or future traces."""
    def __init__(self):
        self.history=OrderedDict()
        self.cov=np.eye(10)*.25
        self.rhs=np.zeros(10)
        self.w=np.zeros(10)
        self.clock=0

    def features(self,h):
        last,count,gap,frequency=h
        age=self.clock-last
        return np.array([1.,1/(age+1),1/(age+1)**.5,math.log1p(count),int(count>=2),
                         frequency*.88**age,1/(1+gap),count/(1+age),int(age==0),int(age<=3)])

    def observe(self,k):
        # Predict the next successful structure with the features available BEFORE that task.
        if self.history:
            x=np.stack([self.features(h) for h in self.history.values()])
            y=np.array([i==k for i in self.history],dtype=float)
            self.cov=.965*self.cov+x.T@x+.035*np.eye(len(self.w))*.25
            self.rhs=.965*self.rhs+x.T@y
            self.w=np.linalg.solve(self.cov,self.rhs)
        self.clock+=1
        if k is None:return
        last,count,gap,f=self.history.pop(k,(self.clock-16,0,16,0))
        self.history[k]=(self.clock,count+1,self.clock-last,1+f*.88**(self.clock-last))
        if len(self.history)>64:self.history.popitem(last=False)

    def estimate(self,k):
        if k not in self.history:return 0.
        return float(np.clip(self.features(self.history[k])@self.w,0.,1.))


class Memory:
    def __init__(self,mode,library,capacity=6):
        self.mode=mode
        self.fixed=initial(library)
        self.base=parts(library)
        self.pools=None
        self.capacity=capacity
        self.entries=OrderedDict()
        self.predictor=Predictor()
        self.tick=0

    def retain(self,code,work):
        self.tick+=1
        if self.mode=="frozen":return None
        t=minimize(code) if code else None
        k=key(t) if t and t not in self.fixed else None
        if self.mode=="learned":self.predictor.observe(k)
        if k is None:return None
        old=self.entries.pop(k,None)
        self.entries[k]=dict(t=t,cost=old["cost"] if old else work,hits=old["hits"]+1 if old else 1,last=self.tick)
        if self.mode=="all" or len(self.entries)<=self.capacity:return None
        def value(i):
            e=self.entries[i]
            if self.mode=="learned":return self.predictor.estimate(i)*e["cost"]
            if self.mode=="lfu":return e["hits"]
            return e["last"]
        lost=min(self.entries,key=value)
        del self.entries[lost]
        return lost

    def answer(self,pairs,query):
        start=time.perf_counter_ns()
        evidence=dict(pairs)
        info={}
        def ask(x):
            if x in evidence:return evidence[x]
            if len(info)>=12:return None
            info[x]=evidence[x]=query(x)
            return info[x]
        code=None
        origin=None
        rejected=0
        # Minimize states across static and retained tables. Never reuse a previous label vector.
        candidates=[(t,"fixed") for t in self.fixed]
        candidates.extend((e["t"],k) for k,e in self.entries.items())
        for t,k in sorted(candidates,key=lambda pair:(len(pair[0]),pair[0])):
            y=g.fit(t,evidence)
            if y is not None:
                candidate=dict(delta=t,output=y)
                if challenge(candidate,evidence,ask):
                    code=candidate
                    origin=k
                    break
                rejected+=1
                break
        route="frozen" if origin=="fixed" else "reuse"
        if not code:
            route="induction"
            result=ext.infer(evidence,allow_partial=True)
            if result["code"]:code=complete(result["code"],ask)
            if code and not challenge(code,evidence,ask):
                rejected+=1
                code=None
        if not code:
            route="repair"
            if self.pools is None:self.pools=slow.extend(self.base)
            result=slow.search(self.pools,evidence,ask)
            if result:
                code=complete(result[0],ask)
                if code and not challenge(code,evidence,ask):
                    rejected+=1
                    code=None
        if code:
            require(all(code["output"][g.state(code["delta"],x)]==y for x,y in evidence.items()),"Refuted result")
        # Use reproducible work tiers, independent of OS timing, as relative miss costs.
        evicted=self.retain(code,4 if route=="repair" else 1)
        return dict(code=code,route=route,origin=origin,rejected=rejected,evicted=evicted,
                    retained=list(self.entries),queries=list(info.items()),ns=time.perf_counter_ns()-start)

    def snapshot(self):
        p=self.predictor
        return dict(mode=self.mode,entries=self.entries,capacity=self.capacity,tick=self.tick,
            history=p.history,clock=p.clock,cov=p.cov.tolist(),rhs=p.rhs.tolist(),weights=p.w.tolist())

    def restore(self,blob):
        require((self.mode,self.capacity)==(blob["mode"],blob["capacity"]),"Incompatible checkpoint")
        self.tick=blob["tick"]
        self.entries=OrderedDict(sorted(blob["entries"].items(),key=lambda z:z[1]["last"]))
        for k,e in self.entries.items():
            require(key(e["t"])==k,"Changed structure")
            e["t"]=tuple(map(tuple,e["t"]))
        p=self.predictor
        p.history=OrderedDict(sorted(blob["history"].items(),key=lambda z:z[1][0]))
        p.clock=blob["clock"]
        p.cov=np.asarray(blob["cov"])
        p.rhs=np.asarray(blob["rhs"])
        p.w=np.asarray(blob["weights"])
