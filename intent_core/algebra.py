"""Small reversible graph of state transitions and relational obligations. No scorer owns the truth."""
import ast,base64,json,re,zlib,math
from forma.paths import canonical,key,require

# Conditional / disallowed / desired are separate relations.
OPS=("equal","predicate","raises","completes","exclude","same","implication","preserve")
SUBSTANTIVE={"equal","predicate","raises","same","implication"}


def normalize(s):
    return ast.unparse(ast.parse(s))


def canonical_binding(setup,expr):
    """Alpha-normalize simple local bindings only when scope is unambiguous."""
    t=ast.parse(setup)
    call=ast.parse(expr,mode="eval")
    safe=not any(isinstance(n,(ast.ClassDef,ast.FunctionDef,ast.Lambda,ast.comprehension,ast.NamedExpr))
                 for part in (t,call)for n in ast.walk(part))
    if safe:
        names={}
        for stmt in t.body:
            if isinstance(stmt,ast.Assign)and len(stmt.targets)==1 and isinstance(stmt.targets[0],ast.Name):
                k=stmt.targets[0].id
                if k not in names:names[k]="ic_var_"+str(len(names))
        forbidden={n.id for a in (t,call)for n in ast.walk(a)if isinstance(n,ast.Name)and n.id.startswith("ic_var_")}
        imported={v.asname or v.name.split(".")[0]for n in t.body if isinstance(n,(ast.Import,ast.ImportFrom))for v in n.names}
        if not forbidden and not imported.intersection(names)and not any(x.startswith("ic_var_")for x in imported):
            # Keep live source behavior when an assignment would shadow a builtin or earlier global.
            import builtins
            if not set(names).intersection(dir(builtins)):
                for part in (t,call):
                    for n in ast.walk(part):
                        if isinstance(n,ast.Name):n.id=names.get(n.id,n.id)
    return ast.unparse(t),ast.unparse(call)


def make(setup,expr,op,want,origin,weight,reason):
    require(op in OPS,"Unknown relation")
    if op=="predicate" and want is True:
        t=ast.parse(expr,mode="eval").body
        if isinstance(t,ast.Compare) and len(t.ops)==1 and isinstance(t.ops[0],ast.Eq):
            left,right=t.left,t.comparators[0]
            if isinstance(left,ast.Constant):left,right=right,left
            try:
                target=ast.literal_eval(right)
                if isinstance(left,(ast.Call,ast.Subscript,ast.Attribute))and type(target)in (str,int,float,bool,tuple,list,dict,type(None)):
                    op,want,expr="equal",target,ast.unparse(left)
            except (TypeError,ValueError,SyntaxError,RecursionError):pass
    setup,expr=canonical_binding(setup,expr)
    if op in ("equal","exclude"):want=repr(want)
    if op in ("predicate","same","implication"):want=bool(want)
    return dict(setup=setup,expr=expr,op=op,want=want,origin=origin,weight=int(weight),reason=reason)


def semantic(p):return (p["setup"],p["expr"],p["op"],p["want"])


def encoded(plans):
    """Wire dictionary, shared state prefixes, shared actions and typed roots."""
    strings=[]
    states=[]
    actions=[]
    roots=[]
    def intern(l,s):
        try:return l.index(s)
        except ValueError:l.append(s);return len(l)-1
    for p in plans:
        parent=-1
        for n in ast.parse(p["setup"]).body:
            parent=intern(states,[parent,intern(strings,ast.unparse(n))])
        a=intern(actions,[parent,intern(strings,p["expr"])])
        roots.append([a,OPS.index(p["op"]),p["want"]])
    # Use small binary references. Lengths describe UTF-8 bytes, not Unicode code points.
    buf=bytearray()
    def number(x):
        while x>=128:
            buf.append(128+(x&127))
            x>>=7
        buf.append(x)
    def text(x):
        raw=x.encode("utf-8")
        number(len(raw))
        buf.extend(raw)
    number(len(strings))
    for x in strings:text(x)
    for group in (states,actions):
        number(len(group))
        for parent,ix in group:
            number(parent+1)
            number(ix)
    number(len(roots))
    for i,op,want in roots:
        number(i);number(op)
        if isinstance(want,bool):number(int(want))
        elif isinstance(want,str):number(2);text(want)
        else:raise ValueError("Noncanonical operand")
    # Same semantic structure, independent lossless transport options.
    rows=canonical([semantic(p)for p in plans])
    return min((b"B"+bytes(buf),b"Z"+zlib.compress(buf,9),b"L"+zlib.compress(rows,9)),key=len)


def decode(blob):
    require(blob and len(blob)<1000000,"Invalid envelope")
    if blob[0]==120: # Original development transport.
        v,s,b,a,r=json.loads(zlib.decompress(blob))
        require(v==1,"Unknown graph version")
    else:
        mode=blob[:1]
        require(mode in (b"B",b"Z",b"L"),"Invalid transport")
        raw=blob[1:]
        if mode!=b"B":
            reader=zlib.decompressobj()
            raw=reader.decompress(raw,2000000)
            require(reader.eof and not reader.unused_data,"Corrupt graph")
        if mode==b"L":
            return [dict(setup=x,expr=y,op=op,want=w)for x,y,op,w in json.loads(raw)]
        pos=0
        def number():
            nonlocal pos
            value=0
            for shift in range(0,28,7):
                require(pos<len(raw),"Truncated reference")
                byte=raw[pos];pos+=1
                value|=(byte&127)<<shift
                if byte<128:return value
            raise ValueError("Out of range")
        def text():
            nonlocal pos
            n=number()
            require(pos+n<=len(raw),"Truncated symbol")
            start=pos;pos+=n
            return raw[start:pos].decode()
        s=[text()for _ in range(number())]
        b,a=[[(number()-1,number())for _ in range(number())]for _ in range(2)]
        r=[]
        for _ in range(number()):
            i,op,kind=number(),number(),number()
            require(kind<=2,"Invalid operand")
            r.append((i,op,text()if kind==2 else bool(kind)))
        require(pos==len(raw),"Trailing data")
    states=[]
    for parent,node in b:
        states.append((states[parent]if parent>=0 else [])+[s[node]])
    result=[]
    for ix,k,w in r:
        parent,code=a[ix]
        setup=normalize("\n".join(states[parent] if parent>=0 else []))
        result.append(dict(setup=setup,expr=s[code],op=OPS[k],want=w))
    return result


def same(x,y):
    if type(x)!=type(y):return False
    if isinstance(x,(tuple,list)):return len(x)==len(y)and all(same(v,w)for v,w in zip(x,y))
    if isinstance(x,dict):return x.keys()==y.keys()and all(same(x[k],y[k])for k in x)
    return x==y


def literal_value(out):
    require(out["phase"]=="value","Missing value")
    try:return ast.literal_eval(out["representation"])
    except (ValueError,SyntaxError,RecursionError):
        require(out["literal"]is not None,"Opaque answer")
        return json.loads(out["literal"])


def judge(p,out):
    # Missing dependencies, setup failure, absent target execution and resource faults never count.
    if not out or not out.get("hit")or out["phase"]not in ("value","observe"):return "unknown"
    exc=out.get("error")
    if exc in ("NameError","ImportError","ModuleNotFoundError","MemoryError","SystemExit","OSError","FileNotFoundError","PermissionError","KeyboardInterrupt","NotImplementedError"):return "unknown"
    op=p["op"]
    want=p["want"]
    if op=="raises":
        if exc and exc!=want:return "unknown"
        return "pass" if exc==want else "fail"
    if op=="completes":
        if not exc:return "pass"
        return "fail"if exc==want or want=="*" else "unknown"
    if exc:
        return "fail"if op=="equal" and exc in ("ValueError","IndexError","KeyError","OverflowError","ZeroDivisionError")else "unknown"
    try:value=literal_value(out)
    except (ValueError,TypeError,SyntaxError,RecursionError):return "unknown"
    if op in ("equal","exclude"):
        expected=ast.literal_eval(want)
        yes=same(value,expected)
        if op=="exclude":yes=not yes
    elif op in ("predicate","same"):
        if type(value)is not bool:return "unknown"
        yes=value==want
    elif op=="implication":
        if type(value)is not tuple or len(value)!=2 or value[0]is not True or type(value[1])is not bool:return "unknown"
        yes=value[1]==want
    else:return "unknown"
    return "pass" if yes else "fail"


def deterministic(out):
    return key({k:v for k,v in out.items()if k in ("kind","phase","error","literal","representation","hit")})
