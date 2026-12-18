"""Restricted, static Boolean decision extraction. No execution of analyzed code."""
import ast,hashlib,time
import z3

class Unknown(Exception):pass

def signature(source,domain):
    return hashlib.sha256((repr(tuple(domain))+'\n'+source).encode()).hexdigest()

def usable(result,source,domain):
    return bool(source and result['complete'] and result['signature']==signature(source,domain))

def compile_body(source,domain,inputs):
    # The supplied domain is an ordered list of primitive Boolean reads.
    tree=ast.parse(source)
    if len(tree.body)!=1 or not isinstance(tree.body[0],ast.FunctionDef):
        raise Unknown('unsupported definition')
    fn=tree.body[0]
    if fn.decorator_list:raise Unknown('decorator')
    body=fn.body[:]
    if ast.get_docstring(fn) is not None:body=body[1:]
    if not body or not isinstance(body[-1],ast.Return):raise Unknown('no final return')
    env=dict(zip(domain,inputs,strict=True))
    if len(env)!=len(domain):raise Unknown('ambiguous input')
    roots={s.split('[')[0].split('.')[0] for s in domain}
    def expr(node):
        if isinstance(node,ast.BoolOp):
            op=z3.And if isinstance(node.op,ast.And) else z3.Or
            return op(*[expr(x) for x in node.values])
        if isinstance(node,ast.UnaryOp) and isinstance(node.op,ast.Not):
            return z3.Not(expr(node.operand))
        if isinstance(node,ast.Constant) and type(node.value) is bool:
            return z3.BoolVal(node.value)
        if isinstance(node,(ast.Name,ast.Attribute,ast.Subscript)):
            key=ast.unparse(node)
            if key in env:return env[key]
            raise Unknown('unbound input')
        raise Unknown('unsupported '+type(node).__name__)
    for line in body[:-1]:
        if not (isinstance(line,ast.Assign) and len(line.targets)==1 and isinstance(line.targets[0],ast.Name)):
            raise Unknown('unsupported statement')
        name=line.targets[0].id
        if name in roots or name in env:raise Unknown('reassigned input or wire')
        env[name]=expr(line.value)
    return expr(body[-1].value)

def analyze(source,domain,limit=4096):
    t=time.perf_counter()
    result=dict(complete=False,calls=0,groups=[],permission=None,signature=signature(source,domain))
    def solve(s):
        remaining=60000-int((time.perf_counter()-t)*1000)
        if remaining<=0 or result['calls']>=limit:raise Unknown('budget')
        s.set(timeout=min(remaining,5000))
        result['calls']+=1
        status=s.check()
        if status==z3.unknown:raise Unknown('solver unknown')
        return s.model() if status==z3.sat else None
    def model(*conditions):
        s=z3.Solver()
        s.add(*conditions)
        return solve(s)
    def active(vars,m):
        return [i for i,x in enumerate(vars) if z3.is_true(m.eval(x,model_completion=True))]
    try:
        if not source:raise Unknown('missing source')
        x=[z3.Bool('x'+str(i)) for i in range(len(domain))]
        y=[z3.Bool('y'+str(i)) for i in range(len(domain))]
        f=compile_body(source,domain,x)
        if model(f,z3.Not(z3.Or(*x))) is not None:raise Unknown('failed baseline')
        g=z3.substitute(f,*zip(x,y))
        repair=model(f,z3.Not(g),z3.And(*[z3.Implies(a,b) for a,b in zip(x,y)]))
        if repair is not None:
            result['repair']=[active(x,repair),active(y,repair)]
            raise Unknown('nonmonotone')
        def term(indices):return z3.And(*[x[i] for i in indices])
        # Every remaining model is a failure outside the already covered regions.
        s=z3.Solver()
        s.add(f)
        terms=[]
        while (m:=solve(s)) is not None:
            candidate=active(x,m)
            s.push()
            while True:
                keep=set(candidate)
                s.add(z3.Not(term(candidate)))
                s.add(*[z3.Not(x[i]) for i in range(len(x)) if i not in keep])
                smaller=solve(s)
                if smaller is None:break
                candidate=active(x,smaller)
            s.pop()
            result['groups'].append(candidate)
            terms.append(term(candidate))
            s.add(z3.Not(terms[-1]))
        if model(z3.Xor(f,z3.Or(*terms))) is not None:raise Unknown('unequal summary')
        if time.perf_counter()-t>60:raise Unknown('time')
        result.update(complete=True,reason='equivalent on declared Boolean domain')
    except (SyntaxError,Unknown,RecursionError,z3.Z3Exception) as exc:
        result['reason']=str(exc)
    result['seconds']=round(time.perf_counter()-t,5)
    return result
