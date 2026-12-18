"""Learn sparse action-dependent effects from interventions. No action semantics or parent labels.
A device exposes its complete state as a bit vector and allows restoring a chosen configuration.
Only use this interface on resettable simulations. An observed response may refute several rules.
"""
from functools import lru_cache
import numpy as np
from . import agency,dynamics as d
from .paths import key,require


@lru_cache(maxsize=8)
def algebra(bits):
    require(type(bits) is int and 1<=bits<=9,"Finite configuration limit")
    n=1<<bits
    states=np.arange(n,dtype=np.int32)
    weights=1<<np.arange(bits,dtype=np.int32)
    masks=np.array(sorted(range(n),key=int.bit_count),dtype=np.int32)
    hits=(states[:,None]&masks[None,:])!=0
    size=np.array([int(m).bit_count() for m in masks])
    return states,weights,masks,hits,size


class Field:
    """One action, all possible input masks for each output. Opposing labels rule out aliases."""
    def __init__(self,bits):
        self.bits=bits
        self.states,self.weights,self.masks,self.hits,self.size=algebra(bits)
        self.valid=np.ones((bits,len(self.masks)),dtype=bool)
        self.data={}
        self.links={}
        self.view=None

    def add(self,x,y):
        require(type(x) is int and type(y) is int and 0<=x<len(self.masks) and 0<=y<len(self.masks),
                "Unknown state")
        if x in self.data:
            require(self.data[x]==y,"Contradictory reset response")
            return
        if self.data:
            changed=np.fromiter((y^z for z in self.data.values()),dtype=np.int32)
            difference=np.fromiter((x^v for v in self.data),dtype=np.int32)
            for bit,w in enumerate(self.weights):
                diff=difference[(changed&w)!=0]
                if diff.size:
                    self.valid[bit]&=self.hits[diff].all(axis=0)
            for j in range(self.bits):
                other=x^(1<<j)
                if other in self.data:
                    for i in range(self.bits):
                        if (y^self.data[other])&(1<<i):
                            self.links.setdefault((j,i),(other,x))
        self.data[x]=y
        self.view=None

    def infer(self):
        if self.view is not None:return self.view
        x=np.array(list(self.data),dtype=np.int32)
        y=np.array(list(self.data.values()),dtype=np.int32)
        # Keep all equally small consistent explanations. Supersets remain available on refutation.
        minimum=self.size[self.valid.argmax(axis=1)]
        outputs,index=np.nonzero(self.valid & (self.size[None,:]==minimum[:,None]))
        masks=self.masks[index]
        rows=np.arange(len(outputs))[:,None]
        table=np.full((len(outputs),len(self.states)),.5,dtype=np.float32)
        table[rows,masks[:,None]&x[None,:]]=(y[None,:]>>outputs[:,None])&1
        values=table[rows,masks[:,None]&self.states[None,:]]
        starts=np.flatnonzero(np.r_[True,outputs[1:]!=outputs[:-1]])
        counts=np.diff(np.r_[starts,len(outputs)])[:,None]
        prob=np.add.reduceat(values,starts,axis=0)/counts
        unknown=np.add.reduceat((values==.5).astype(np.int32),starts,axis=0)/counts
        disagreement=np.maximum(0,4*prob*(1-prob)-unknown)
        # Commitment uses a single sparse rule per effect. Unknowns back off to empirical majority.
        chosen=values[starts].copy()
        if len(y):
            majority=(((y[:,None]&self.weights)>0).mean(axis=0)>.5)
            chosen=np.where(chosen==.5,majority[:,None],chosen)
        predictions=((chosen>.5)*self.weights[:,None]).sum(axis=0)
        parents=self.masks[index[starts]]
        self.view=dict(prob=prob,unknown=unknown,disagreement=disagreement,
                       counts=counts[:,0],parents=parents,predictions=predictions)
        return self.view

    def pack(self):
        v=self.infer()
        return dict(parents=v["parents"].tolist(),ties=v["counts"].tolist(),
                    witnesses=[[j,i,a,b] for (j,i),(a,b) in sorted(self.links.items())],
                    uncertain=(np.any((v["prob"]!=0)&(v["prob"]!=1),axis=0)).nonzero()[0].tolist(),
                    predictions=v["predictions"].tolist())


def relevance(fields,goal):
    """Trace possible antecedents of a goal through two imagined steps."""
    weights=fields[0].weights
    direct=(weights&goal)!=0
    focus=direct.astype(float)
    needed=goal
    for factor in (.5,.25):
        more=0
        for field in fields:
            for j,m in enumerate(field.infer()["parents"]):
                if needed&(1<<j):more|=int(m)
        focus+=factor*((weights&more)!=0)
        needed=more
    return focus


def priority(field,control,focus):
    v=field.infer()
    novelty=v["unknown"]
    dispute=v["disagreement"]
    importance=1+.22*focus
    utility=((.65+control["exploration"])*novelty+(1+control["verify"])*dispute)
    scores=(importance[:,None]*utility).sum(axis=0)
    # Once candidate rules agree, seek single-coordinate witnesses for inferred edges.
    if not scores.any() and field.data:
        for i,m in enumerate(v["parents"]):
            for j in range(field.bits):
                if int(m)&(1<<j) and (j,i) not in field.links:
                    for x in field.data:
                        if (int(v["predictions"][x])^int(v["predictions"][x^(1<<j)]))&(1<<i):
                            scores[x^(1<<j)]+=importance[i]
    if field.data:scores[list(field.data)]=-np.inf
    return scores


def restore(packet,source):
    require(packet["source"]==source and packet["digest"]==key({k:v for k,v in packet.items() if k!="digest"}),
            "Changed knowledge or different source")
    return d.Dynamics(tuple(range(1<<packet["bits"])),tuple(zip(*(f["predictions"] for f in packet["fields"]))))


def acquire(observe,source,bits,width,budget,seed,goal,*,mode="live",prior=None):
    """One chronological sensory stream drives model selection, attention and affect."""
    require(type(bits) is int and 1<=bits<=9,"Invalid bit count")
    require(mode in ("live","passive","fixed","blind") and 1<=width<=32 and
            0<=goal<1<<bits and 0<=budget<=width*(1<<bits),"Invalid setting")
    fields=[Field(bits) for _ in range(width)]
    events=[]
    if prior:
        restore(prior,source)
        require((prior["bits"],prior["width"],prior["mode"])==(bits,width,mode),"Incompatible memory")
        for a,x,y in prior["observations"]:fields[a].add(x,y)
    old=prior or {}
    person=agency.Character(old.get("person"))
    observations=list(old.get("observations",[]))
    rng=np.random.default_rng(seed)
    for step in range(budget):
        sizes=np.array([len(f.data) for f in fields])
        if sizes.min()==1<<bits:break
        # Treat controls equally and allocate state tests within each control.
        a=int(rng.choice(np.flatnonzero(sizes==sizes.min())))
        f=fields[a]
        v=f.infer()
        control=person.control() if mode!="fixed" else dict(verify=.5,exploration=.5)
        focus=relevance(fields,goal) if mode!="blind" else np.zeros(bits)
        if mode=="passive":
            scores=np.zeros(1<<bits)
            scores[list(f.data)]=-np.inf
        else:scores=priority(f,control,focus)
        x=int(rng.choice(np.flatnonzero(scores==scores.max())))
        prediction=int(v["predictions"][x])
        uncertainty=float((v["unknown"][:,x]+v["disagreement"][:,x]).mean())
        impact=float(((prediction&goal)==goal)) if mode!="blind" else .5
        y=d.effect(observe(a,x))
        f.add(x,y)
        miss=float(prediction!=y)
        person.feel(agency.Experience(float(v["unknown"][:,x].mean()),miss,uncertainty,impact,
                    1-uncertainty,1-miss,obstruction=miss,chance_to_learn=max(uncertainty,miss)))
        events.append([a,x,prediction,y,uncertainty,control["exploration"],control["verify"]])
        observations.append([a,x,y])
    packed=[f.pack() for f in fields]
    out=dict(bits=bits,width=width,mode=mode,source=source,fields=packed,goal=goal,
             observations=observations,events=events,person=person.memory(),parent=old.get("digest"))
    return dict(out,digest=key(out))


def plan(model,start,mask,value,limit=5):
    """Shortest predicted route. Reverse traversal exposes necessary intermediate sets."""
    require(0<=start<len(model) and 0<=value<len(model) and 0<=mask<len(model) and
            value&mask==value and 0<=limit<=16,"Invalid objective")
    targets={q for q,y in enumerate(model.output) if (y&mask)==value}
    distance={q:0 for q in targets}
    layers=[targets]
    while start not in distance and len(layers)<=limit:
        nxt={q for q,row in enumerate(model.transitions) if q not in distance
             and any(r in layers[-1] for r in row)}
        if not nxt:break
        for q in nxt:distance[q]=len(layers)
        layers.append(nxt)
    if start not in distance:return None
    q=start
    steps=[]
    while distance[q]:
        a=next(j for j,r in enumerate(model.transitions[q]) if distance.get(r)==distance[q]-1)
        q=model.transitions[q][a]
        steps.append([a,q])
    return dict(steps=steps,remaining=[len(x) for x in layers])
