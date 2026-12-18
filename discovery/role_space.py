"""Learn repair directions in a growing vocabulary of unnamed structural roles."""
import ast,collections,functools,math
from scipy import sparse,optimize
import numpy as np
from .joint_python import patch

def symbol(t):
    if isinstance(t,ast.Constant):
        return "literal/"+(repr(t.value)if type(t.value)in (bool,int,type(None))and t.value in (-1,0,1,2,None)else type(t.value).__name__)
    if isinstance(t,ast.Call)and isinstance(t.func,ast.Name):
        import builtins
        if t.func.id in vars(builtins):return "call/"+t.func.id
    if isinstance(t,ast.Name):return type(t.ctx).__name__
    if isinstance(t,(ast.BinOp,ast.AugAssign,ast.UnaryOp,ast.BoolOp)):return type(t.op).__name__
    if isinstance(t,ast.Compare):return "cmp/"+type(t.ops[0]).__name__
    return type(t).__name__

def roles(src):
    d=collections.Counter()
    refs=collections.defaultdict(list)
    try:root=ast.parse(src)
    except (ValueError,SyntaxError,RecursionError):return collections.Counter({"invalid":1})
    def visit(t,path):
        label=symbol(t)
        for k in (0,1,2):
            if k<=len(path):d["tree "+"/".join((path[-k:]if k else [])+[label])]+=1
        if isinstance(t,(ast.arg,ast.Name)):
            refs[t.arg if isinstance(t,ast.arg)else t.id].append((label,path[-1]))
        children=[]
        for field,v in ast.iter_fields(t):
            for i,n in enumerate(v if isinstance(v,list)else [v]):
                if not isinstance(n,(ast.expr,ast.stmt,ast.arguments,ast.arg,ast.comprehension,ast.keyword,ast.Slice)):continue
                role=label+"."+field+(str(min(i,2))if field=="args"else "")
                children.append(symbol(n))
                visit(n,path+[role])
        for a,b in zip(children,children[1:]):d["joint "+label+" "+a+" "+b]+=1
    visit(root,[])
    for uses in refs.values():
        bind=[r for t,r in uses if t!="Load"]
        loads=[r for t,r in uses if t=="Load"]
        if not bind:continue
        d["uses "+str(min(4,len(loads)))]+=1
        for b in bind:
            if not loads:d["unused "+b]+=1
            for u in loads:d["flow "+b+" "+u]+=1
        for a,b in zip(loads,loads[1:]):d["share "+a+" "+b]+=1
    return d

def vectors(src,base,options):
    before=roles(src)
    bits,lines=base
    for e in options:
        after=roles(patch(src,[e]))
        delta={k:float(np.sign(after[k]-before[k]))for k in before.keys()|after.keys()if after[k]!=before[k]}
        f=e["op"].split("/")[0]
        delta["family "+f]=1.
        for k in ("pass","fail"):
            ids=[j for j,v in enumerate(bits)if bool(v)==(k=="pass")and j<len(lines)]
            count=sum(e["line"]in lines[j]for j in ids)/max(1,len(ids))
            delta["hit "+k]=count
            delta[k+" "+f]=count
        yield delta

class Roles:
    def __init__(self):
        self.vocab={}
        self.weights=np.zeros(0)
    def matrix(self,groups,fit=False):
        if fit:
            freq=collections.Counter(k for g in groups for row in g for k in row)
            self.vocab={k:i for i,k in enumerate(sorted(k for k,n in freq.items()if n>=4))}
        idx=[]
        at=[0]
        values=[]
        for g in groups:
            for d in g:
                for k,v in sorted(d.items()):
                    if k in self.vocab:
                        idx.append(self.vocab[k])
                        values.append(v)
                at.append(len(idx))
        return sparse.csr_matrix((values,idx,at),shape=(len(at)-1,len(self.vocab)))
    def fit(self,episodes):
        examples=[(x,y)for x,y in episodes if any(y)and not all(y)]
        groups,labels=zip(*examples)
        a=self.matrix(groups,True)
        y=np.concatenate([np.asarray(v,float)/sum(v)for v in labels])
        group=np.repeat(np.arange(len(groups)),list(map(len,groups)))
        start=np.cumsum([0]+list(map(len,groups)))[:-1]
        def loss(w):
            logit=a@w
            logit-=np.maximum.reduceat(logit,start)[group]
            prob=np.exp(logit)
            z=np.add.reduceat(prob,start)
            delta=prob/z[group]-y
            return np.log(z).sum()-logit@y+2*w@w,a.T@delta+4*w
        fit=optimize.minimize(loss,np.zeros(a.shape[1]),method="L-BFGS-B",jac=True,options={"maxiter":100})
        self.weights=fit.x
        return len(groups)
    def score(self,group):
        return self.matrix([group])@self.weights
    def export(self):
        return dict(vocab=self.vocab,weights=self.weights.tolist())
    @classmethod
    def restore(cls,data):
        m=cls()
        m.vocab=data["vocab"]
        m.weights=np.asarray(data["weights"])
        return m
