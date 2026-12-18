"""Learn reusable action contexts from base tests. Hold the original assertion as a guard."""
import ast,re,collections,copy,math
from .algebra import make
from .guest import validate
from .readout import blocks,scope,polarity,arrange,parse_nodes,parse_lit,POS,FIX,NEG,uses
from .project import modules
from forma.paths import key
from forma.contracts import compare

SLOT="INTENT_LITERAL_SLOT"
CUE=re.compile(r"\b(?:input|source|string|example|following|using|given|this|sample|reproduc\w*|when|parse|convert|render)\b",re.I)
CODE=re.compile(r"(?m)^\s*(?:from [.\w]+ import|import \w|>>>|class \w|def \w|Traceback|assert |print\(|[a-zA-Z_]\w*\s*=\s*\w+[.(])")


def words(s):return set(re.findall(r"[a-z]{3,}",s.lower()))


def data_blocks(s):
    out=[]
    for i,lang,x in blocks(s):
        if lang in ("line","inline","prompt","python","py","python3","ipython","shell","bash","pycon","traceback"):continue
        if not 0<len(x)<=1550 or CODE.search(x):continue
        prefix=scope(s,i).split("\n")[-3:]
        context=" ".join(prefix)[-130:].strip()
        if FIX.search(context):continue
        local=prefix[-1].strip() if prefix else ""
        role=polarity(local or context)
        if re.search(r"\b(?:output|result|renders?|produces?|becomes?|generates?|gives?|getting)\b",context[-55:],re.I)and not role:role=-1
        if CUE.search(local) and not POS.search(local):role=0
        if re.fullmatch(r"(?i)(?:the |original |sample )?(?:input|source|example|given|sample|reproducer)",local):role=0
        if re.search(r"(?i)\b(?:expected|wanted|desired|correct)\b",local) and not NEG.search(local):role=1
        out.append((i,x,role,lang,context))
    return out


def ancestors(tree):
    for fn in ast.walk(tree):
        if not isinstance(fn,(ast.FunctionDef,ast.AsyncFunctionDef))or not fn.name.startswith("test"):continue
        scope0=[]
        values={}
        for stmt in fn.body:
            if isinstance(stmt,ast.Assign)and len(stmt.targets)==1 and isinstance(stmt.targets[0],ast.Name):
                values[stmt.targets[0].id]=stmt.value
                scope0.append(stmt)
            if not isinstance(stmt,(ast.Assert,ast.Expr)):continue
            match=compare(stmt)
            if not match:continue
            expr,y,_=match
            yield expr,y,scope0.copy(),values.copy(),fn.name
            continue
        # A caller often names the result before the assertion.
        for stmt in fn.body:
            if not isinstance(stmt,ast.Assert):continue
            t=stmt.test
            if not isinstance(t,ast.Compare)or len(t.ops)!=1 or not isinstance(t.ops[0],ast.Eq):continue
            left=t.left
            if isinstance(left,ast.Name)and left.id in values:
                yield values[left.id],t.comparators[0],scope0.copy(),values.copy(),fn.name


def exemplars(files,index):
    inventory=[]
    for p,s in sorted(files.items()):
        if "test"not in p.lower()or len(s)>250000:continue
        try:t=ast.parse(s)
        except (ValueError,SyntaxError,RecursionError):continue
        imports=[n for n in t.body if isinstance(n,(ast.Import,ast.ImportFrom))]
        for expr,expected,body,values,label in ancestors(t):
            if isinstance(expected,ast.Name):expected=values.get(expected.id,expected)
            if not isinstance(expected,ast.Constant)or type(expected.value)is not str:continue
            if not isinstance(expr,ast.Call)or not expr.args or "self"in uses(expr):continue
            x=expr.args[0]
            if isinstance(x,ast.Name):x=values.get(x.id,x)
            if not isinstance(x,ast.Constant)or type(x.value)is not str:continue
            if x.value==expected.value or max(len(x.value),len(expected.value))>650:continue
            sample=copy.deepcopy(expr)
            sample.args[0]=ast.Constant(SLOT)
            env=arrange(imports+body,sample,index)
            tmpl=ast.unparse(sample)
            if len(env)>1200 or len(tmpl)>450 or tmpl.count(repr(SLOT))!=1:continue
            try:validate(env,tmpl,index[0])
            except (ValueError,SyntaxError,RecursionError):continue
            inventory.append((env,tmpl,x.value,expected.value,label,p))
            if len(inventory)>=400:return inventory
    return inventory


def public_api(files,index,brief):
    candidates=[]
    for name,(path,package) in modules(files).items():
        if "."in name:continue
        try:t=ast.parse(files[path])
        except (SyntaxError,ValueError,RecursionError):continue
        for n in t.body:
            if isinstance(n,ast.FunctionDef):
                if n.name.startswith("_")or n.decorator_list:continue
                args=n.args.args+n.args.posonlyargs
                if not args or len(args)-len(n.args.defaults)>1:continue
                salience=2*int(n.name==name or n.name in brief)+len(words(brief)&words(n.name+" "+(ast.get_docstring(n)or "")[:200]))
                candidates.append((-salience,"import "+name,f"{name}.{n.name}({SLOT!r})"))
            if isinstance(n,ast.ImportFrom):
                for a in n.names:
                    member=a.asname or a.name
                    if member.isidentifier()and member[0].islower()and (member==name or member in brief):
                        candidates.append((-4,"import "+name,f"{name}.{member}({SLOT!r})"))
    return [(e,t)for _,e,t in sorted(candidates)[:4]]


def infer(s,files,index):
    """
    Transfer action templates, not expected values. Test a new obligation under
    the condition that the pre-existing contract still holds.
    """
    inputs=data_blocks(s)
    relations=[]
    for i,(j,b,role,lang,context)in enumerate(inputs):
        if not role or i==0:continue
        for k,a,other,_,pre in inputs[:i][:3]:
            if other==1 or a==b:continue
            if other==-1 and k!=inputs[0][0]:continue
            if role<0 and not NEG.search(context)and not POS.search(s):continue
            relations.append((a,b,role,j))
    # Inline pairs are only admissible with explicit effect language.
    for m in re.finditer(r"\x60([^\n\x60]{1,250})\x60\s+(?:should|must|is expected to)\s+(?:produce|render(?: as)?|become|return|be (?:rendered|converted|formatted) (?:as|to))\s+\x60([^\n\x60]{1,250})\x60",s,re.I):
        if "("not in m[1]:relations.append((m[1],m[2],1,m.start()))
    # Retain causally ordered preconditions. A report of an exception is a witness,
    # never evidence that the author wants the exception.
    from .readout import ERROR,INLINE
    from .hypotheses import expectation_error
    errors=sorted(set(ERROR.findall(s))-set(expectation_error(s)))
    raw=[(j,x)for j,x,r,k,p in inputs if r<=0 and len(x)<=1200 and not ERROR.search(x)]
    if not raw:
        for m in INLINE.finditer(s):
            x=m[1]
            if 1<len(x)<250 and not x.isidentifier()and not any(c in x for c in "()=")and not ERROR.search(x):
                raw.append((m.start(),x))
    if not relations and not (raw and errors):return
    examples=exemplars(files,index)
    support=collections.Counter((e,t)for e,t,*_ in examples)
    def score(example):
        env,t,a,b,label,path=example
        clues=words(label+" "+t+" "+path)
        return (len(clues&words(s)),support[env,t],-len(env+t),-len(a+b))
    ports={}
    for env,t,a,b,label,path in sorted(examples,key=score,reverse=True):
        ports.setdefault((env,t),(a,b,label))
        if len(ports)==6:break
    for p in public_api(files,index,s):ports.setdefault(p,None)
    for pos,x in raw[:2]:
        for err in errors[:2]:
            for (env,t),anchor in list(ports.items())[:7]:
                action=t.replace(repr(SLOT),repr(x))
                yield make(env,action,"completes",err,pos,48,"transfer reported exception")
    for x,y,role,pos in relations[:4]:
        for (env,t),anchor in ports.items():
            action=t.replace(repr(SLOT),repr(x))
            if role==1:
                if anchor:
                    origin=t.replace(repr(SLOT),repr(anchor[0]))
                    obs=f"(({origin}) == {anchor[1]!r}, ({action}) == {y!r})"
                    yield make(env,obs,"implication",True,pos,78,"test-derived guarded transfer")
                else:
                    yield make(env,action,"equal",y,pos,57,"public interface correspondence")
            else:yield make(env,action,"exclude",y,pos,35,"reported output via source interface")
