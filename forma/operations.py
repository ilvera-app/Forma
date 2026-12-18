"""A masked AST operation. Only work on the caller-supplied syntax. Never execute it on the host."""
import ast,copy,math,re,operator,builtins,random,time
from collections import defaultdict,Counter
from .paths import *
from . import lab
from .adaptive import tokens

FAMILIES={
    "binary":"Add Sub Mult Div FloorDiv Mod Pow LShift RShift BitOr BitAnd BitXor MatMult".split(),
    "compare":"Eq NotEq Lt LtE Gt GtE Is IsNot In NotIn".split(),
    "unary":"Not Invert USub UAdd".split(),
    "call":"abs all any ascii bin bool chr complex dict divmod enumerate filter float format frozenset hex int isinstance len list map max min oct ord pow range repr reversed round set slice sorted str sum tuple zip".split(),
    "method":sorted(set(w for t in (math,str,int,float,dict,tuple,list,set) for w in dir(t)
                      if not w.startswith("_") and callable(getattr(t,w))))
}


def holes(tree):
    for n in ast.walk(tree):
        if isinstance(n,ast.BinOp):yield n,'binary'
        if isinstance(n,ast.UnaryOp):yield n,'unary'
        if isinstance(n,ast.Compare)and len(n.ops)==1:yield n,'compare'
        if isinstance(n,ast.Call):
            if isinstance(n.func,ast.Name):yield n,'call'
            if isinstance(n.func,ast.Attribute):yield n,'method'


def operation(n,k):
    if k=="compare":return type(n.ops[0]).__name__
    if k in ("binary","unary"):return type(n.op).__name__
    return n.func.id if k=="call" else n.func.attr


def replace(n,k,op):
    if k=="compare":n.ops=[getattr(ast,op)()]
    elif k in ("binary","unary"):n.op=getattr(ast,op)()
    elif k=="call":n.func.id=op
    else:n.func.attr=op


def context(f,n,kind):
    # The hidden token and enclosing operator itself are never emitted as features.
    links={child:p for p in ast.walk(f)for child in ast.iter_child_nodes(p)}
    parent=links.get(n)
    out=["parent:"+type(parent).__name__]
    if kind=="compare":args=[n.left,n.comparators[0]]
    elif kind=="binary":args=[n.left,n.right]
    elif kind=="unary":args=[n.operand]
    else:args=n.args
    out.append("arity:"+str(len(args)))
    if kind=="method":
        receiver=n.func.value
        out.append("receiver:"+type(receiver).__name__)
        if isinstance(receiver,ast.Name):out+=["recv:"+w for w in sorted(tokens(receiver.id))]
    for j,a in enumerate(args[:4]):
        slot=str(j)
        out.append(slot+":"+type(a).__name__)
        if isinstance(a,ast.Constant):out.append(slot+":literal"+type(a.value).__name__+":"+repr(a.value)[:15])
        if isinstance(a,ast.Name):out+=["arg:"+w for w in sorted(tokens(a.id))]
        if isinstance(a,ast.Call):
            if isinstance(a.func,ast.Name):out.append(slot+":use:"+a.func.id)
            if isinstance(a.func,ast.Attribute):out.append(slot+":use:"+a.func.attr)
    out+=["name:"+w for w in sorted(tokens(f.name))]
    return sorted(set(out))


def parse(body,index):
    tree=ast.parse(body)
    f=next(n for n in tree.body if isinstance(n,ast.FunctionDef))
    n,k=list(holes(tree))[index]
    return tree,f,n,k


def lexicon(archive):
    counts=defaultdict(Counter)
    for k,op,features in archive:
        counts[k]["*"]+=1
        counts[k][op]+=1
        for feat in features:counts[k+"|"+feat][op]+=1
    return dict(counts)


class Retriever:
    def __init__(self,index,model=None):
        self.index=index
        self.model=model

    def rank(self,job):
        tree,f,n,k=parse(job["masked"],job["hole"])
        require(k==job["kind"],"Unstable slot")
        opts=list(FAMILIES[k])
        features=context(f,n,k)
        if k=="method" and isinstance(n.func.value,ast.Name) and n.func.value.id=="math":
            opts=[v for v in opts if hasattr(math,v)]
        terms=tokens(job["brief"]+" "+job["name"])
        dist=self.index[k]
        scores={}
        for op in opts:
            freq=(dist.get(op,0)+.5)/(dist["*"]+len(opts)*.5)
            score=math.log(freq)+1.2*int(op.lower() in terms)
            for x in features:
                c=self.index.get(k+"|"+x,{})
                if c:score+=math.log((c.get(op,0)+60*freq)/((sum(c.values())+60)*freq))
            scores[op]=score
        if self.model:scores=self.model.operation(job,features,scores)
        result=[]
        for op in sorted(opts,key=lambda x:(-scores[x],x))[:64]:
            replace(n,k,op)
            text=ast.unparse(tree)
            result.append((op,text,scores[op]))
        return result

    def solve(self,job,visible,mode):
        start=time.perf_counter_ns()
        ranking=self.rank(job)
        name=job["name"]
        calls=[x for x,y in visible]
        expected=[y for x,y in visible]
        end=len(calls)-1
        # The final public case can reject the chosen submission but cannot guide search.
        steps=[]
        proposals=[]
        seen=set(range(min(2,end)))
        chosen=None
        def ask():
            left=sorted(set(range(end))-seen)
            while left and proposals:
                def contrast(j):
                    groups=Counter(key(row[j])for op,txt,row in proposals)
                    return len(proposals)**2-sum(z*z for z in groups.values()),-j
                j=max(left,key=contrast)
                left.remove(j)
                seen.add(j)
                proposals[:]=[p for p in proposals if p[2][j]["ran"] and lab.equal(p[2][j]["value"],expected[j])]
        levels={"fixed":[4],"wide":[64],"adaptive":[4,16,64],"cautious":[4,16,64],"prior":[1]}
        offset=0
        for stop in levels[mode]:
            batch=ranking[offset:stop]
            if not batch:break
            offset+=len(batch)
            replies,fees=lab.execute([x[1] for x in batch],name,calls[:end],mode="exact",size=32)
            for (op,txt,_),b in zip(batch,replies):
                if len(b.results)==end and all(b.results[j]["ran"] and lab.equal(b.results[j]["value"],expected[j]) for j in seen):
                    proposals.append((op,txt,b.results))
            before=len(proposals)
            ask()
            steps.append(dict(examined=offset,initial=before,remaining=len(proposals),seen=len(seen),receipt=fees["receipt"]))
            if proposals:
                chosen=proposals[0]
                if mode!="cautious" or len(proposals)==1:break
        reason="no surviving candidate"
        if chosen:
            if mode=="cautious" and len(proposals)>1:
                reason="ambiguous evidence"
                chosen=None
            else:
                (test,),receipt=lab.execute([chosen[1]],name,calls,mode="exact")
                if not test.matched(expected):
                    reason="independent public failure"
                    chosen=None
                else:reason="verified on public calls"
        return dict(code=chosen[1]if chosen else None,op=chosen[0]if chosen else None,work=offset,steps=steps,
                    reason=reason,ns=time.perf_counter_ns()-start,receipt=key(visible),first=ranking[0][0]if ranking else None)
