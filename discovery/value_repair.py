"""Post-diagnosis, bounded synthesis on existing defaults and type guards."""
import ast,re,collections,itertools
from discovery.field_think import outcomes,judge,normalize
from discovery.field_edits import offsets,bounds
from forma.paths import key

def options(packet,text):
    files=packet["source"]
    trace=collections.defaultdict(set)
    for path,line in packet["baseline"]["lines"]:trace[path].add(line)
    found={}
    for path,hit in trace.items():
        src=files[path]
        try:tree=ast.parse(src)
        except SyntaxError:continue
        pos=offsets(src)
        for f in ast.walk(tree):
            if not isinstance(f,ast.FunctionDef)or not any(f.lineno<=k<=f.end_lineno for k in hit):continue
            def offer(n,expr,op,score):
                a,b=bounds(src,pos,n)
                try:ast.parse(src[:a]+expr+src[b:])
                except SyntaxError:return
                e=[path,a,b,expr]
                found[key(e)]=(score,dict(edit=e,op=op))
            # Ground allowed types in the operand forms mentioned in the report.
            classes=[]
            for k,v in [("list","list"),("string","str"),("tuple","tuple"),("integer","int"),("dict","dict"),("float","float")]:
                if re.search(r"\b"+k+r"s?\b",text,re.I):classes.append(v)
            typegroups={c.args[1].id for c in ast.walk(f)if isinstance(c,ast.Call)and getattr(c.func,"id","")=="isinstance"and len(c.args)==2 and isinstance(c.args[1],ast.Name)}
            for n in ast.walk(f):
                if not isinstance(n,ast.Assign)or n.lineno not in hit:continue
                if isinstance(n.value,ast.Tuple)and any(getattr(t,"id",None)in typegroups for t in n.targets):
                    prior=[ast.unparse(t)for t in n.value.elts]
                    missing=[k for k in classes if k not in prior]
                    for width in range(1,len(missing)+1):
                        for group in itertools.combinations(missing,width):
                            offer(n.value,"("+", ".join(prior+list(group))+")","extend type set",10+width)
            for n in ast.walk(f):
                if not isinstance(n,ast.BinOp)or n.lineno not in hit:continue
                parts=[v for v in ast.walk(n)if isinstance(v,ast.BoolOp)and isinstance(v.op,ast.Or)]
                # Search subexpressions of the existing expression and fragments of
                # its own literals. Never paste the requested output into code.
                if not parts:continue
                alt=set()
                for v in ast.walk(n):
                    if isinstance(v,ast.Constant)and isinstance(v.value,str)and len(v.value)<36:
                        alt.add(repr(v.value))
                        alt.update(repr(x)for x in re.findall(r"\w+|[^\w\s]+",v.value))
                    elif isinstance(v,ast.Name):alt.add(v.id)
                default=ast.unparse(n)
                for b in parts:
                    for raw in b.values[:-1]:
                        if not isinstance(raw,ast.Name):continue
                        for z in sorted(alt):
                            for guard,weight in [(raw.id+" == ''",5),(raw.id+" is None",4),("not "+raw.id,3)]:
                                offer(n,"("+z+" if "+guard+" else "+default+")","conditional alternative",weight)
    return [v for _,v in sorted(found.values(),key=lambda pair:-pair[0])]

def solve(packet,text):
    ops=options(packet,text)[:48]
    goal=packet["test"]
    suite=[goal]+[t["test"]for t in packet["controls"]]
    for j in range(0,len(ops),8):
        items=ops[j:j+8]
        for edit,out in zip(items,outcomes(packet["source"],[goal],items)):
            if not out or judge(goal,out[0])!="pass":continue
            replay=outcomes(packet["source"],suite,[edit])[0]
            if replay and len(replay)==len(suite)and judge(goal,replay[0])=="pass"and all(normalize(v)==q["observed"]for v,q in zip(replay[1:],packet["controls"])):
                return dict(edit=edit["edit"],op=edit["op"],charged=j+len(items))
    return dict(edit=None,charged=len(ops))
