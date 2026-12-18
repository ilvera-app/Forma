"""Learn predictive relationships by contrasting futures. Resettable deterministic interfaces only."""
import random

from . import agency,coordinates,coordination,dynamics as d,grounded
from .contextual import LocalStudent
from .paths import key,require


class Conditional(LocalStudent):
    """Split an alias within the predictive context of a simpler learned coordinate."""
    def __init__(self,reader,context=None):
        super().__init__(reader)
        self.context=context
        self.roots={}

    def leaf(self,x):
        q=self.context.advance(x) if self.context else 0
        self.tree=self.roots.setdefault(q,{"test":(),"children":{}})
        return super().leaf(x)

    def split(self,seq,source):
        model=self.model
        expected,actual=model.forecast(seq),self.reader(seq)
        require(expected!=actual,"No refutation")
        # Prefer an already observed contrast. Short separators reduce future table cost.
        for j in range(len(seq)-1,0,-1):
            left=self.access[model.advance(seq[:j-1])]+seq[j-1:j]
            right=self.access[model.advance(seq[:j])]
            if left==right:continue
            test=seq[j:]
            samples=self.reader.responses
            if left+test in samples and right+test in samples and samples[left+test]!=samples[right+test]:
                node=self.leaf(right)
                require(node is self.leaf(left),"Unrelated states")
                node.update(test=test,children={samples[right+test]:{"state":node.pop("state")}})
                self.leaf(left)
                self.refuted.append(dict(trace=seq,source=source,previous=model.identity,expected=expected,
                    observed=actual,left=left,right=right,distinction=test,
                    left_observed=samples[left+test],right_observed=samples[right+test]))
                self.dimensions.append(test)
                self.close()
                return
        return super().split(seq,source)


def project(reader,enc,bit,cap):
    view=d.Instrument(reader.width,lambda x:enc[reader(x)],reader.identity,cap)
    view.responses={x:enc[y] for x,y in reader.responses.items()}
    return coordination.fit(view,bit,cap,Conditional)[0]


def fit_parts(reader,enc,limit):
    parts=[None,None]
    cap=min(reader.budget,reader.cost+limit)
    for _ in range(6):
        before=reader.cost
        for i in (0,1):
            parts[i]=project(reader,enc,i,min(cap,reader.cost+14))
        for i,m in enumerate(parts):
            if m and any(m.forecast(x)!=((enc[y]>>i)&1) for x,y in reader.responses.items()):
                parts[i]=None
        if reader.cost==before or all(parts):break
    return parts


def decode(parts,enc):
    m=grounded.combine(parts)
    if m:return d.Dynamics(tuple(enc.index(y) for y in m.output),m.transitions)


def ask(s,rng,person,target):
    # Compare uncertain state merges with longer extrapolations. Prefer a question relevant to the goal.
    ctrl=person.control() if person else dict(exploration=.5,verify=.5)
    # A cached question list is valid only for the hypothesis which generated it.
    if getattr(s,"agenda_for",None)!=s.model.identity:
        s.agenda_for=s.model.identity
        items=[]
        for q,prefix in s.model.access.items():
            for a,r in enumerate(s.model.transitions[q]):
                x=prefix+(a,)
                if s.model.access[r]==x:continue
                for b in s.alphabet:
                    path=x+(b,)
                    if path in s.reader.responses:continue
                    y=s.model.forecast(path)
                    # A surprising misclassification near a heavily used transition
                    # can have many downstream effects. Ask about it earlier.
                    reach=sum(r in row for row in s.model.transitions)
                    diversity=len({s.model.forecast((b,),j) for j in s.model.access
                                   if s.model.output[j]==s.model.output[r]})
                    score=(.08*reach+.18*diversity+.32*ctrl["verify"]*(target==y)
                            -.12*len(path)+.4*rng.random())
                    items.append((score,path))
        s.agenda=sorted(items)
    while s.agenda and rng.random()>.33*ctrl["exploration"]:
        _,x=s.agenda.pop()
        if x not in s.reader.responses:return x
    for _ in range(12):
        x=tuple(rng.choices(s.alphabet,k=rng.randint(5,10)))
        if x not in s.reader.responses:return x
    return next(s.challenges(2),None)


def learn(reader,target,seed,person,*,use_parts=True,use_context=True):
    rng=random.Random(seed)
    trace=[]
    decisions=[]
    enc=costs=None
    current=None
    student=None
    context=None
    route="joint"
    def experience(x,model):
        prediction=model.forecast(x)
        y=reader(x)
        miss=y!=prediction
        if person:
            person.feel(agency.Experience(min(1.,len(x)/9),float(miss),1/(1+len(model)),
                        float(prediction==target),1.,float(not miss),obstruction=float(miss)))
        trace.append([x,prediction,y])
        return miss
    try:
        if use_parts:
            enc,costs=coordinates.basis(reader)
            while True:
                parts=fit_parts(reader,enc,50)
                decisions.append(dict(cost=reader.cost,sizes=[len(m) if m else None for m in parts]))
                if not all(parts) or (reader.cost>85 and max(map(len,parts))>1.6*min(map(len,parts))):
                    if use_context:context=min((m for m in parts if m),key=len,default=None)
                    break
                current=decode(parts,enc)
                if not current:break
                route="product"
                while reader.cost<reader.budget:
                    x=tuple(rng.choices(range(reader.width),k=rng.randint(5,10)))
                    if x not in reader.responses and experience(x,current):break
                if reader.cost==reader.budget:break
        if reader.cost<reader.budget:
            route="conditional" if context else "joint"
            student=Conditional(reader,context)
            student.close()
            student.reconcile()
            while reader.cost<reader.budget:
                current=student.model
                x=ask(student,rng,person,target)
                if x is None:break
                if experience(x,current):
                    student.split(x,"predicted consequence")
                    student.reconcile()
    except (d.Exhausted,coordinates.StopActions):
        pass
    if student and student.model:current=student.model
    return current,dict(route=route,probes=trace,choices=decisions,encoding=enc,
              splits=student.refuted if student else [],context=context.pack() if context else None)


def structure(model):
    """Report observable predictive dependence. A response here is not an intervention."""
    reachable=list(model.access)
    cuts=[tuple(int(y in (0,b)) for y in range(4)) for b in (1,2,3)]
    def partition(labels):
        cls=list(labels)
        while True:
            codes={}
            updated=[codes.setdefault((cls[q],tuple(cls[r] for r in model.transitions[q])),len(codes))
                        for q in range(len(model))]
            if updated==cls:return updated
            cls=updated
    joint=partition(model.output)
    results=[]
    for cut in cuts:
        cls=partition([cut[y] for y in model.output])
        previous={}
        witness=None
        for q in reachable:
            k=cut[model.output[q]]
            p=previous.setdefault(k,q)
            if cls[p]!=cls[q]:
                reduced=d.Dynamics(tuple(cut[y] for y in model.output),model.transitions)
                witness=dict(left=model.access[p],right=model.access[q],test=reduced.difference(reduced,p,q))
                break
        results.append(dict(cut=cut,states=len({cls[q] for q in reachable}),
                     whole=len({joint[q] for q in reachable}),contrast=witness))
    return results


def acquire(observe,source,preference,seed,*,budget=384,actions=2000,mode="live",prior=None):
    require(mode in ("live","joint","fixed","blind","no_context"),"Unknown mode")
    require(budget>=1 and actions>=0 and 0<=preference<4,"Invalid limits")
    prior=prior or {}
    require(not prior or (prior["source"]==source and prior["mode"]==mode and
            prior["digest"]==key({k:v for k,v in prior.items() if k!="digest"})),"Invalid prior")
    old=prior.get("records",[])
    def checked(x):
        if reader.events+len(x)>actions:raise coordinates.StopActions
        y=d.effect(observe(x))
        require(y<4,"Unsupported response")
        return y
    reader=d.Instrument(3,checked,source,len(old)+budget)
    reader.responses={d.word(x,3):d.effect(y) for x,y in old}
    require(len(reader.responses)==len(old),"Duplicate observation")
    person=agency.Character(prior.get("person"))
    model,log=learn(reader,None if mode=="blind" else preference,seed,
                    None if mode=="fixed" else person,use_parts=mode!="joint",use_context=mode!="no_context")
    conflicts=sum(not model or model.forecast(x)!=y for x,y in reader.responses.items())
    links=structure(model) if model else []
    out=dict(links=links,source=source,mode=mode,records=reader.transcript()["observations"],steps=reader.events,
             added=reader.cost-len(old),conflicts=conflicts,model=model.pack() if model else None,
             person=person.memory(),parent=prior.get("digest"),**log)
    return dict(out,digest=key(out))
