"""A conflict in explicit requirements dominates salience, even if a candidate reproduces."""
import ast
from .algebra import normalize,same


def condition(p):
    op=p["op"]
    expr=p["expr"]
    if op in ("equal","exclude"):return (p["setup"],expr),op,ast.literal_eval(p["want"])
    if op in ("raises","completes"):return (p["setup"],expr),op,p["want"]
    if op!="predicate"or not p["want"]:return
    tree=ast.parse(expr,mode="eval").body
    if isinstance(tree,ast.Compare)and len(tree.ops)==1 and isinstance(tree.ops[0],(ast.Eq,ast.NotEq)):
        left,right=tree.left,tree.comparators[0]
        if isinstance(left,ast.Constant):left,right=right,left
        try:value=ast.literal_eval(right)
        except (SyntaxError,ValueError,TypeError):return
        return (p["setup"],ast.unparse(left)),"equal"if isinstance(tree.ops[0],ast.Eq)else"exclude",value


def conflicts(plans):
    claims={}
    blocked={}
    for i,p in enumerate(plans):
        if p["reason"]not in ("explicit assertion","direct example","expected transcript","inline expectation",
               "sentence expectation","explicit raises context","requested exception","inline reported exception"):continue
        row=condition(p)
        if row is None:continue
        binding,k,val=row
        for other,ok,ov in claims.get(binding,[]):
            different=(k==ok=="equal"and not same(val,ov)or k==ok=="raises"and val!=ov or
                     {k,ok}=={"equal","raises"}or {k,ok}=={"equal","exclude"}and same(val,ov)or
                     {k,ok}=={"completes","raises"}and val==ov)
            if different:
                blocked[other]=blocked[i]=dict(action=binding[1],alternatives=[(ok,repr(ov)),(k,repr(val))])
        claims.setdefault(binding,[]).append((i,k,val))
    return list({str(x):x for x in blocked.values()}.values())
