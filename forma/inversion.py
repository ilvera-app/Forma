"""Work backward from an observed caller to the local answer it requires.

Eligible unknowns are *calls*, not variables in source text. The same owner,
definition and inputs in two different tests produce a single unknown. No
choice of a convenient solution to a singular system counts as evidence.
"""
from __future__ import annotations

import ast,math
from collections import Counter,defaultdict
from dataclasses import dataclass
from fractions import Fraction
from functools import cached_property

from .concepts import Term,Outside,arg,execute,same,value
from .effects import Connections
from .linked import link
from .paths import canonical,digest,key,require
from .project import parse_python
from .python_edge import functions

MAX_CALLS=256
MAX_EQUATIONS=512
SCOPE="Necessary under pure integer returns and the recorded static caller equations. No authority."


def bounded(n):
    if abs(n).bit_length()>2048:raise Outside("Rational arithmetic bound")
    return n


def update(target,other,factor):
    for k,v in other.items():
        w=target.get(k,0)+factor*v
        if w:
            bounded(w.numerator)
            bounded(w.denominator)
            target[k]=w
        else:target.pop(k,None)


def encode(row):
    return [[i,int(f.numerator),int(f.denominator)]for i,f in sorted(row.items())if f]


def verify(system):
    """Check a certificate by combining original equations, without elimination."""
    rows=system["equations"]
    n=len(system["calls"])
    require(len(rows)<=MAX_EQUATIONS and n<=MAX_CALLS,"Large claim")
    known=set()
    for solution in system["forced"]:
        q=solution["index"]
        require(type(q)is int and 0<=q<n and q not in known and type(solution["answer"])is int,"Invalid role")
        known.add(q)
        terms={}
        wanted=Fraction()
        proof=solution["proof"]
        require(0<len(proof)<=len(rows),"Missing dependency")
        for i,a,b in proof:
            require(type(i)is int and 0<=i<len(rows)and type(a)is int and type(b)is int and b>0,
                    "Bad combination")
            m=Fraction(bounded(a),bounded(b))
            e=rows[i]
            update(terms,dict(e["coefficients"]),m)
            wanted+=m*e["result"]
        require(terms=={q:1}and wanted==solution["answer"],"No proof of this required output")
    return len(known)


def eliminate(system):
    """Exact sparse row reduction. Retain the origin combination of each proved unit row."""
    pivots={}
    for i,rec in enumerate(system["equations"]):
        rhs=Fraction(rec["result"])
        row={j:Fraction(k)for j,k in rec["coefficients"]}
        witness={i:Fraction(1)}
        for slot in sorted(set(row)&set(pivots)):
            if slot not in row:continue
            base,val,proof=pivots[slot]
            factor=-row[slot]
            update(row,base,factor)
            update(witness,proof,factor)
            rhs+=factor*val
        if not row:
            if rhs:return dict(status="inconsistent observations",rank=len(pivots),forced=[],conflict=encode(witness))
            continue
        slot=min(row)
        norm=row[slot]
        basis={j:x/norm for j,x in row.items()}
        rebased={j:x/norm for j,x in witness.items()}
        rhs/=norm
        for other,(prev,old,proof)in list(pivots.items()):
            if slot not in prev:continue
            x=-prev[slot]
            update(prev,basis,x)
            update(proof,rebased,x)
            pivots[other]=prev,old+x*rhs,proof
        pivots[slot]=basis,rhs,rebased
    forced=[]
    for i,(basis,val,proof)in sorted(pivots.items()):
        if len(basis)!=1:continue
        if val.denominator!=1:
            return dict(status="fractional result required",rank=len(pivots),forced=[],conflict=encode(proof))
        forced.append(dict(index=i,answer=value(int(val)),proof=encode(proof)))
    # An integral example is needed for consistency. Setting the free
    # variables to zero often suffices. Otherwise ask a bounded integer solver.
    example={k:int(v)for k,(_,v,_)in pivots.items()}
    equations=system["equations"]
    if any(v.denominator!=1 for _,v,_ in pivots.values()):
        import z3
        ctx=z3.Context()
        solver=z3.Solver(ctx=ctx)
        solver.set(timeout=400)
        slots=[z3.Int("role"+str(i),ctx=ctx)for i in range(len(system["calls"]))]
        for r in equations:
            if r["coefficients"]:solver.add(sum(slots[j]*k for j,k in r["coefficients"])==r["result"])
        status=solver.check()
        if status!=z3.sat:
            return dict(status="inconsistent integer observations"if status==z3.unsat else "integer proof unavailable",
                        rank=len(pivots),forced=[])
        example={i:solver.model().eval(t,model_completion=True).as_long()for i,t in enumerate(slots)}
    require(all(sum(example.get(j,0)*k for j,k in e["coefficients"])==e["result"]for e in equations),
            "No consistent interpretation")
    return dict(status="complete"if len(forced)==len(system["calls"])else "ambiguous",
           rank=len(pivots),forced=forced)


class Unknowns(Connections):
    """Stop substitution at the requested definitions. Never use their current answer."""
    def __init__(self,project,subjects):
        super().__init__(project)
        self.subjects=subjects

    def inline(self,path,name,depth=0):
        slot=path,name
        if slot not in self.subjects:return super().inline(path,name,depth)
        _,defs,imports,blocked=self.module(path)
        require(name not in blocked and name in defs and name not in imports,"Unresolved subject",Outside)
        count=self.subjects[slot]
        self.walk.add(slot)
        return Term("requested",tuple(arg(j)for j in range(count)),slot),count


def affine(t,inputs,values):
    """Obtain constant plus a linear combination of unresolved concrete calls."""
    def expand(v):return affine(v,inputs,values)
    if t.name=="requested":
        require(not any(q.name=="requested"for a in t.args for q in a.parts()),"Nested unresolved inputs",Outside)
        row=tuple(q.solve(inputs)for q in t.args)
        loc=dict(owner=t.atom[0],name=t.atom[1],arguments=list(row))
        token=key(loc)
        values[token]=loc
        return 0,{token:1}
    if not any(v.name=="requested"for v in t.parts()):
        scalar=t.solve(inputs)
        require(type(scalar)is int,"Non-integer context",Outside)
        return scalar,{}
    if t.name=="negate":
        c,d=expand(t.args[0])
        return -c,{k:-v for k,v in d.items()}
    if t.name=="choose"and not any(v.name=="requested"for v in t.args[0].parts()):
        condition=t.args[0].solve(inputs)
        require(type(condition)is bool,"Unknown branch",Outside)
        return expand(t.args[1 if condition else 2])
    require(t.name in ("combine","difference","product"),"Non-affine caller",Outside)
    a,one=expand(t.args[0])
    b,two=expand(t.args[1])
    if t.name=="product":
        require(not(one and two),"Non-linear coupling",Outside)
        factor=a if two else b
        return bounded(a*b),{k:bounded(factor*v)for k,v in (two or one).items()if factor*v}
    scale=1 if t.name=="combine"else -1
    update(one,two,scale)
    return bounded(a+scale*b),one


def observations(project,subjects,definitions):
    from .intent import test_examples
    # Incoming test references are checked against the actual importing
    # file. The dependency closure is only a way to narrow the investigation.
    solver=Unknowns(project,subjects)
    callers=set(project.close({p for p,n in subjects},hints=True))
    names={q for q,where in definitions.items()if any(path in callers for path in where)}
    values={}
    equations=[]
    usable={}
    skipped=Counter()
    for name,args,y,proof in test_examples(project,names,definitions):
        path=proof.get("owner")
        if not path or path not in callers or type(y)is not int:continue
        parent=path,name
        solver.walk=set()
        try:
            body=solver.inline(path,name)
            if not body or not solver.walk.intersection(subjects):continue
            t,width=body
            if len(args)!=width:raise Outside("Wrong arity")
            if parent not in usable:
                usable[parent]=link(project,path,name).identity
            found={}
            b,row=affine(t,args,found)
            if not found:continue
        except (ValueError,TypeError,SyntaxError,KeyError,IndexError,RecursionError,OverflowError)as exc:
            if solver.walk.intersection(subjects):skipped[str(exc)[:96]]+=1
            continue
        if len(equations)>=MAX_EQUATIONS or len(values.keys()|found.keys())>MAX_CALLS:
            raise Outside("Caller evidence exceeds the bound")
        values.update(found)
        equations.append(dict(path=path,name=name,inputs=args,goal=y,origin=proof,caller=usable[parent],
                   dependencies=[[p,n,project.manifest[p]]for p,n in sorted(solver.walk)],
                   coefficients=row,result=bounded(y-b)))
    ordered=sorted(values)
    positions={v:i for i,v in enumerate(ordered)}
    for t in equations:t["coefficients"]=sorted([[positions[k],v]for k,v in t["coefficients"].items()])
    system=dict(revision=project.revision,calls=[values[k]for k in ordered],equations=equations,
                scope=SCOPE,unsupported=dict(skipped),authority=None)
    system.update(eliminate(system))
    verify(system)
    return system


@dataclass(frozen=True)
class Inference:
    system:dict
    request:str
    revision:str
    roles:tuple
    receipt:str

    def validate(self,project,brief):
        require((project.revision,key(brief))==(self.revision,self.request)and
                 self.receipt==key([self.system,self.request,self.revision,self.roles]),"Stale consequence")
        verify(self.system)

    def bind(self,project,brief,active,examples,problems):
        self.validate(project,brief)
        require(all(name in active for _,name in self.roles),"Out of scope binding")
        if self.system["status"]not in ("ambiguous","complete"):
            problems.append(dict(problem=self.system["status"],witness=self.receipt))
            return
        already={name:{key(x):y for x,y,_ in examples.get(name,[])}for _,name in self.roles}
        for v in self.system["forced"]:
            i,y=v["index"],v["answer"]
            c=self.system["calls"][i]
            name,path,args=c["name"],c["owner"],c["arguments"]
            require((path,name)in self.roles,"Incorrect owner")
            if key(args)in already[name]:
                if not same(already[name][key(args)],y):
                    problems.append(dict(problem="A caller contradicts a direct example",name=name,
                                    arguments=args,witness=self.receipt))
                continue
            origin=dict(kind="necessary effect under recorded caller equations",owner=path,
                    source=self.receipt,index=i,proof=key(v),scope=SCOPE,authority=None)
            examples[name].append((args,y,origin))

    def brief(self):
        system=self.system
        return dict(proof=self.receipt,roles=self.roles,observed=len(system["equations"]),rank=system["rank"],
             unique=len(system["forced"]),unknown=len(system["calls"])-len(system["forced"]),
             status=system["status"],unsupported=system["unsupported"],permission=None)


def infer(project,brief,protected=()):
    """Only explicit names with a declared integer return can become variables."""
    import re
    from .intent import providers
    definitions=providers(project)
    roles={}
    marked=set(re.findall(r"\b[a-zA-Z_]\w*\b",brief))&definitions.keys()
    if not 1<=len(marked)<=3:return None
    for name in sorted(marked):
        if len(definitions[name])!=1:return None
        path,=definitions[name]
        if path in protected:continue
        body=project.source(path)
        sig=next((x for x in functions(body)if x.name==name),None)
        if not sig:return None
        fn=next(q for q in parse_python(body).body if getattr(q,"lineno",None)==sig.line)
        if not isinstance(fn,ast.FunctionDef)or not isinstance(fn.returns,ast.Name)or fn.returns.id!="int":
            return None
        roles[path,name]=len(sig.parameters)
    if not roles:return None
    try:system=observations(project,roles,definitions)
    except Outside:
        # Never use an incomplete elimination as a set of confirmed examples.
        system=dict(revision=project.revision,calls=[],equations=[],scope=SCOPE,unsupported={},
                    authority=None,forced=[],rank=0,status="caller evidence exceeds the bound")
    if system["status"]=="complete"and (not system["calls"]or
         not any((t["path"],t["name"])not in roles for t in system["equations"])):return None
    identity=tuple(sorted(roles))
    stamp=key([system,key(brief),project.revision,identity])
    return Inference(system,key(brief),project.revision,identity,stamp)


def actual(branch,inference):
    """Test the witnessed outer behavior as printed, without the symbolic placeholders."""
    from . import lab
    groups=defaultdict(list)
    for e in inference.system["equations"]:groups[e["path"],e["name"]].append(e)
    results=[]
    for (path,name),items in groups.items():
        unit=link(branch,path,name)
        for start in range(0,len(items),64):
            batch=items[start:start+64]
            inputs=[q["inputs"]for q in batch]
            (out,),cost=lab.execute([unit.source],name,inputs,mode="exact")
            require(out.source==unit.identity and key(out.calls)==key(inputs)and out.name==name,
                    "Unbound caller behavior")
            ok=len(out.results)==len(batch)and all(v["ran"]and same(v["value"],e["goal"])
                              for e,v in zip(batch,out.results,strict=True))
            results.append(dict(path=path,name=name,source=unit.identity,records=len(batch),matches=ok,
                     evidence=key(batch),observation=out.summary(),effort=cost))
    return dict(records=results,confirmed=bool(results)and all(v["matches"]for v in results),
               scope="actual isolated definitions in the reconstructed preview")
