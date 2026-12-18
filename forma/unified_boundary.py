"""Use the existing integer semantics to distinguish competing observable hypotheses."""
from . import proof,targets,concepts as c,unified_search as u
from .paths import require,key

def domain(rows):
    types=tuple(c.kind(v)for v in rows[0][0])
    if not all(t in (c.INT,c.BOOL)for t in types):return None
    if not all(tuple(c.kind(v)for v in x)==types for x,y in rows):return None
    return types

def translation(card,rows):
    types=domain(rows)
    if not types:return None
    names=tuple("x"+str(i)for i in range(len(types)))
    try:
        unit=targets.Unit("compute",names,c.Term.read(card["term"]),tuple(tuple(x)for x,y in rows))
        require(unit.text()==card["text"],"Wrong source")
        wasm=targets.emit(unit.name,unit.term,types)
        return proof.translation(unit,wasm,unit.inputs,timeout=100)
    except (ValueError,TypeError,KeyError,IndexError,ArithmeticError):return None

def disagreement(rows,left,right):
    import z3
    types=domain(rows)
    if not types or left==right:return None
    names=tuple("x"+str(i)for i in range(len(types)))
    try:
        a,b=[proof.python_expression(p,"compute",names,types)for p in (left,right)]
        xs=[z3.Int(n)if t==c.INT else z3.Bool(n)for n,t in zip(names,types)]
        box=(-32,32)
        sa,_=proof.symbolic(a,xs,box,False,z3)
        sb,_=proof.symbolic(b,xs,box,False,z3)
        solver=z3.Solver();solver.set(timeout=100)
        for v in xs:
            if z3.is_int(v):solver.add(v>=box[0],v<=box[1])
        solver.add(sa!=sb if a.kind==b.kind else z3.BoolVal(True))
        for x,_ in rows:solver.add(z3.Or(*(v!=w for v,w in zip(xs,x))))
        status=solver.check()
        if status==z3.sat:
            m=solver.model()
            x=[m.eval(v,model_completion=True).as_long()if z3.is_int(v)else z3.is_true(m.eval(v,model_completion=True))for v in xs]
            first=proof.direct(a,x);second=proof.direct(b,x)
            require(not c.same(first,second),"Spurious witness")
            return dict(status="different",box=box,input=x,predictions=[first,second])
        return dict(status="agree in box"if status==z3.unsat else "unknown",box=box)
    except (ValueError,TypeError,KeyError,ArithmeticError,z3.Z3Exception):return None
