"""Forma chapter 1. Single-writer reference runtime. No external actions."""
import heapq, json, math, uuid
from typing import NamedTuple
from threading import RLock

class Reject(ValueError): pass

def require(test, why):
    if not test: raise Reject(why)

def frozen(v):
    if type(v) in (tuple,list): return tuple(frozen(x) for x in v)
    if type(v) is float: require(math.isfinite(v),'nonfinite')
    else: require(type(v) in (str,bool,int,type(None)),'unsupported value')
    return v

def same(a,b):
    if type(a)!=type(b):return False
    if isinstance(a,tuple):
        return a is b or (len(a)==len(b) and all(same(u,v) for u,v in zip(a,b)))
    return a==b

class Node(NamedTuple):
    op:str
    args:tuple=()
    param:object=None

class Thought(NamedTuple):
    branch:str
    revision:int
    writes:tuple
    reason:str
    base:object
    event:str

def evaluate(n,values):
    op,a,p=n
    if op=='select':
        s,t,f=a
        require(type(values[s]) is bool,'selector')
        j=t if values[s] else f
        return values[j],(s,j)
    if op in ('all','any'):
        stop=op=='any'
        unknown=False
        for i,k in enumerate(a):
            v=values[k]
            require(type(v) is bool or v is None,'logic input')
            if v is stop:return stop,a[:i+1]
            unknown |= v is None
        return None if unknown else not stop,a
    if op=='gate':
        v=values[a[0]]
        require(type(v) is bool or v is None,'non-Boolean guard')
        return v is True,a
    if op=='eq':
        x,y=(values[k] for k in a)
        return None if x is None or y is None else same(x,y),a
    if op=='view':
        # A finite categorical decision tree encoded as immutable tuples.
        model=values[a[0]];reads=[a[0]]
        while model[0]=='split':
            _,idx,options,default=model
            require(type(idx) is int and 0<=idx<len(a)-1,'unknown feature')
            k=a[idx+1];reads.append(k)
            model=next((child for key,child in options if same(key,values[k])),default)
        require(model[0]=='leaf','bad model')
        return model[1],tuple(reads)
    if op=='rank':
        # Values are a sparse histogram of paired outcomes and a list of linear utilities.
        dist,utilities=(values[k] for k in a)
        scores=[sum(count*sum(c*bit for c,bit in zip(row,bits,strict=True))
                    for bits,count in dist) for row in utilities]
        return max(range(len(scores)),key=scores.__getitem__),a
    if op=='tuple':return tuple(values[k] for k in a),a
    if op=='sum':
        require(all(type(values[k]) is int for k in a),'integer sum')
        return sum(values[k] for k in a),a
    if op=='ge':
        value=values[a[0]]
        return None if value is None else value>=p,a
    raise Reject('unknown operation')

class World:
    strategies=('full','closure','static','active')
    def __init__(self,nodes,initial,strategy='active',branch=None,parent=None):
        require(strategy in self.strategies,'strategy')
        self.lock=RLock();self.strategy=strategy
        self.branch=branch or uuid.uuid4().hex;self.parent=parent;self.revision=0
        self.events=[];self.nodes=tuple(Node(op,tuple(a),frozen(p)) for op,a,p in nodes)
        self.initial={i:frozen(v) for i,v in initial.items()}
        self.values=[];self.reads=[];self.trusted=[];self.stamps=[]
        self.subs=[set() for _ in self.nodes] if strategy!='full' else None
        for i,n in enumerate(self.nodes):
            require(all(type(k) is int and 0<=k<i for k in n.args),'cycle or invalid edge')
            if n.op=='source':
                require(not n.args and i in self.initial,'source')
                require(n.param in ('observed','intent','preference','model','assumption'),'origin')
                v=self.initial[i];r=();trust=n.param=='observed'
            else:
                require(i not in self.initial and n.args,'derived target')
                trust=all(self.trusted[k] for k in n.args) and n.op not in ('view','rank')
                if n.op=='gate':require(trust and len(n.args)==1,'untrusted evidence')
                v,r=evaluate(n,self.values)
            self.values.append(v);self.reads.append(r);self.trusted.append(trust);self.stamps.append(0)
            if self.subs is not None:
                for k in (r if strategy=='active' else n.args):self.subs[k].add(i)
        require(len(self.initial)==sum(n.op=='source' for n in self.nodes),'initial keys')
        self.work=0
    def version(self,rev):
        return tuple(t.event for t in self.events[rev-1]) if rev else self.branch
    def propose(self,writes,reason):
        with self.lock:
            return Thought(self.branch,self.revision,tuple((i,frozen(x)) for i,x in writes),reason,self.version(self.revision),uuid.uuid4().hex)
    def commit(self,*thoughts):
        with self.lock:
            require(thoughts,'empty batch')
            writes={}
            for t in thoughts:
                require(t.branch==self.branch and t.revision==self.revision and t.base==self.version(self.revision),'stale or foreign')
                require(type(t.reason) is str and t.reason and t.writes,'missing reason or write')
                for i,x in t.writes:
                    require(type(i) is int and i in self.initial,'source writes only')
                    require(i not in writes,'conflicting thought')
                    writes[i]=frozen(x)
            mode=self.strategy;queue=[];queued=set();undo={};self.work=0
            def activate(i):
                if self.subs is None:return
                for j in self.subs[i]:
                    if j not in queued:heapq.heappush(queue,j);queued.add(j)
            def install(i,v,r):
                old=self.values[i];prior=self.reads[i]
                undo[i]=(old,prior,self.stamps[i])
                changed=not same(old,v)
                if mode=='active' and r!=prior:
                    for k in set(prior)-set(r):self.subs[k].remove(i)
                    for k in set(r)-set(prior):self.subs[k].add(i)
                self.values[i]=v;self.reads[i]=r
                if changed or r!=prior or i in writes:self.stamps[i]=self.revision+1
                if changed or mode=='closure':activate(i)
            try:
                for i,v in writes.items():install(i,v,())
                def refresh(j):
                    self.work+=1
                    v,r=evaluate(self.nodes[j],self.values)
                    install(j,v,r)
                if mode=='full':
                    for j,n in enumerate(self.nodes):
                        if n.op!='source':refresh(j)
                else:
                    while queue:refresh(heapq.heappop(queue))
            except Exception:
                for j,(v,r,s) in undo.items():
                    if mode=='active':
                        for k in self.reads[j]:self.subs[k].discard(j)
                        for k in r:self.subs[k].add(j)
                    self.values[j]=v;self.reads[j]=r;self.stamps[j]=s
                raise
            self.revision+=1;self.events.append(tuple(thoughts))
            return self.work
    def trace(self,i):
        with self.lock:
            pending=[i];out={}
            while pending:
                j=pending.pop()
                if j in out:continue
                out[j]=(self.stamps[j],self.nodes[j].op,self.reads[j])
                pending.extend(self.reads[j])
            return out
    def ticket(self,i):
        with self.lock:
            require(type(i) is int and 0<=i<len(self.nodes) and self.parent is None and self.nodes[i].op=='gate' and self.values[i] is True,'no authority')
            return (self.branch,i,tuple(sorted((k,self.version(s),r) for k,(s,_,r) in self.trace(i).items())))
    def current(self,ticket):
        try:return self.ticket(ticket[1])==ticket
        except Reject:return False
    def fork(self):
        with self.lock:
            return World(self.nodes,{k:self.values[k] for k in self.initial},self.strategy,
                         uuid.uuid4().hex,(self.branch,self.revision,self.version(self.revision)))
    def dump(self):
        with self.lock:
            return json.dumps([self.nodes,sorted(self.initial.items()),self.strategy,
                               self.branch,self.parent,self.events],separators=(',',':'),allow_nan=False)
    @classmethod
    def load(cls,blob,until=None):
        nodes,initial,mode,branch,parent,events=json.loads(blob)
        require(until is None or 0<=until<=len(events),'revision')
        w=cls(nodes,dict(initial),mode,branch,frozen(parent))
        for batch in events[:until]:
            w.commit(*(Thought(b,r,frozen(x),why,frozen(start),uid) for b,r,x,why,start,uid in batch))
        return w
