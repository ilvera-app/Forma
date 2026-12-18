"""Relations over observed states, including new arguments, changes and local controls."""
from .readout import *
from .algebra import make,normalize
from .hypotheses import safe_event,positive_literals

SIGNALS=[
 (r"greater than|higher than|strictly increasing|increase[sd]? (?:the|in)|must increase",">"),
 (r"smaller than|lower than|strictly decreasing","<"),
 (r"(?:never|not(?: ever)?) decrease|at least as (?:large|high)|greater than or equal",">="),
 (r"(?:never|not(?: ever)?) increase|at most as (?:large|high)|less than or equal","<="),
]
RELATION=re.compile(r"\b(?:should|must|always|expect\w*|requires?|ought|supposed|desired)\b",re.I)


def phrases(text,index):
    # Expressions in plain English, beyond fences and doctest prompts. No guessed arguments.
    for m in re.finditer(r"(?<![.\w])(?:[A-Za-z]\w*\.)*[A-Za-z]\w*\(",text):
        tail=text[m.start():m.start()+360].splitlines()[0]
        if len(tail)>320:continue
        for match in reversed(list(re.finditer(r"[\]\)]",tail))):
            expr=tail[:match.end()]
            rest=tail[match.end():]
            if not re.search(r"\b(?:should|expect\w*|return\w*|when|raise\w*|instead|must|but|gives?)\b|->|==",rest,re.I):continue
            nodes=parse_nodes(expr)
            if len(nodes)!=1 or not isinstance(nodes[0],ast.Expr):continue
            node=nodes[0].value
            if not isinstance(node,(ast.Call,ast.Subscript,ast.Attribute)):continue
            env=arrange([],node,index)
            e=Event(env,ast.unparse(node),rest,m.start(),0,"sentence","","",False)
            if not safe_event(e,index):continue
            for y in positive_literals(rest):yield make(env,e.expr,"equal",y,e.index,96,"sentence expectation")
            break


def quoted_outputs(text):
    """High precision literal and displayed alternatives from a target clause."""
    for m in re.finditer(r"(?i)(?:\bshould\b|\bmust\b|\bexpected\b|\bwant\b|\bprefer\b|\bdesired\b)[^.\n]{0,80}?(?:return|be |produce|give|generate|like |output|result|instead|:|is )([^\n]{1,260})",text):
        v=m[0]
        if not re.search(r"\b(?:should|must|expected|desired)\b",v,re.I):continue
        if " or "in v and not re.search(r"\b(?:either|one of|output|allowable)\b",v,re.I):continue
        choices=[]
        for q in re.finditer(r"([\x60'\"])([^\x60'\"\n]{1,145})\1",v):
            raw=q[2]
            if raw.endswith("()")or raw.isidentifier()and not raw.islower():continue
            if raw[:1]in ("(","[","{"):continue
            if re.search(r"(?i)instead of|rather than|but (?:it|instead)",v[:q.start()]):break
            if "("in raw and ")"in raw and "<"not in raw:continue
            choices.append(raw)
        if choices and len(choices)<=3:yield m.start(),choices


def laws(text,index):
    yield from phrases(text,index)
    evs=[e for e in events(text,index)if safe_event(e,index)]
    quotes=list(quoted_outputs(text))
    for e in evs:
        expr=e.expr
        x=ast.parse(expr,mode="eval").body
        if not isinstance(x,(ast.Call,ast.Subscript,ast.Attribute,ast.BinOp)):continue
        for j,values in quotes:
            if abs(j-e.index)>2000 or len(evs)>14:continue
            if len(values)==1:
                if values[0]in ("true","false","null","none"):continue
                yield make(e.setup,"str("+expr+")","equal",values[0],j,68,"requested representation")
            elif re.search(r"\b(?:either|one of|output)\b",text[j:j+250],re.I):
                yield make(e.setup,"str("+expr+") in "+repr(tuple(values)),"predicate",True,j,74,"requested alternatives")
        if not isinstance(x,ast.Call):continue
        call=ast.unparse(x.func)
        arg=None
        if isinstance(x.func,ast.Attribute)and isinstance(x.func.value,ast.Name):
            v=x.func.value.id
            if any(v in defs(s)and isinstance(s,ast.Assign)for s in parse_nodes(e.setup)):arg=v
        if arg:
            for signal,op in SIGNALS:
                for m in re.finditer(signal,text,re.I):
                    prev=text[max(0,m.start()-160):m.start()]
                    if not RELATION.search(prev)or NEG.search(prev[-35:]):continue
                    if not re.search(r"\b(?:self|previous|current|original|input|start|old|before|increas\w*|decreas\w*)\b",text[m.start()-20:m.end()+70],re.I):continue
                    yield make(e.setup,f"({expr}) {op} ({arg})","predicate",True,m.start(),88,"ordered change")
        if len(x.args)!=1 or x.keywords:continue
        first=ast.unparse(x.args[0])
        if re.search(r"\bidempoten\w*|(?:twice|second time).{0,55}(?:same|unchanged|no change)",text,re.I):
            yield make(e.setup,f"{call}({expr}) == ({expr})","same",True,e.index,89,"fixed point")
        if re.search(r"case.insensitive|ignore.{0,6}case|regardless of (?:the )?case",text,re.I)and isinstance(x.args[0],ast.Constant)and type(x.args[0].value)is str:
            alt=x.args[0].value.swapcase()
            if alt!=x.args[0].value:yield make(e.setup,f"{call}({alt!r}) == ({expr})","same",True,e.index,80,"case invariance")
        if re.search(r"\b(?:round.trip|reversible|inverse (?:of|function))",text,re.I):
            if isinstance(x.args[0],ast.Call)and len(x.args[0].args)==1:
                yield make(e.setup,f"({expr}) == ({ast.unparse(x.args[0].args[0])})","same",True,e.index,78,"inverse composition")
    # Relations joining distinct narratives through shared bindings.
    for m in re.finditer(r"\x60([^\n\x60]+)\x60\s*(?:should|must|is supposed to|is expected to)?\s*(?:be |give |return |produce )?(?:the )?(?:same (?:result )?as|equal to|equivalent to|==)\s*\x60([^\n\x60]+)\x60",text,re.I):
        left,right=m[1],m[2]
        nodes=parse_nodes(f"({left}) == ({right})")
        if not nodes or not isinstance(nodes[0],ast.Expr):continue
        stmt=nodes[0].value
        if not any(isinstance(v,ast.Call)for v in ast.walk(stmt)):continue
        candidates=[q.setup for q in evs if q.expr in (left,right)]+[arrange([],stmt,index)]
        for setup in candidates[:4]:yield make(setup,ast.unparse(stmt),"same",True,m.start(),89,"declared equivalence")
