"""Translate a report into source-bound statements and observations. No project imports here."""
import ast,re,textwrap,warnings
from dataclasses import dataclass
from .algebra import normalize
from .project import roots,modules
from .prior import CALL
from forma.paths import key

POS=re.compile(r"\b(?:expect(?:ed|ing)?|want(?:ed)?|correct(?:ly)?|should|must|desired|supposed|ideal(?:ly)?|ought|instead of getting|intended|would like|need(?:s)? to|right result|would be nice)\b",re.I)
NEG=re.compile(r"\b(?:wrong|actual(?:ly)?|unexpected|incorrect|bug(?:gy)?|current(?:ly)?|broken|bad|inconsistent|isn't right|erroneous|undesired|fails?|fails? to|problem|invalid|instead I get)\b",re.I)
FIX=re.compile(r"\b(?:possible fix|suggested fix|patch|implementation|proposed solution|workaround|fix would|pull request|suggested solution)\b",re.I)
ERROR=re.compile(r"\b([A-Z]\w*(?:Error|Exception)|Exception|StopIteration|KeyError|IndexError)\b")
ASKERR=re.compile(r"(?:should|must|expect(?:ed|ing)?|instead of|supposed to|needs? to|want(?:ed)?)\s+(?:\w+\s+){0,4}?(?:raise|raising|throw|an?\b|fail with)\s*[\x60'\" ]*(?:\w+\.)?([A-Z]\w*(?:Error|Exception)|Exception|StopIteration)\b",re.I)
NOERR=re.compile(r"(?:should|must|does|do|would)\s+(?:no longer|not|never)\s+(?:be\s+)?(?:rais|throw|fail|crash)|without\s+(?:an?\s+)?(?:error|exception|raising)",re.I)
PROMPT=re.compile(r"^\s*(?:>>>|In \[\d+\]:|ipdb>)\s?(.*)")
FENCE=re.compile(r"(?ms)^[ \t]*(\x60{3,}|~{3,})[ \t]*([^\n]*)\n(.*?)^[ \t]*\1[ \t]*$")
INLINE=re.compile(r"(?<!\x60)\x60([^\n\x60]{1,660})\x60(?!\x60)")


def clean(s):
    return re.sub(r"\r+\n","\n",s).replace("\r","\n").strip()


def polarity(s):
    if re.search(r"\b(?:not expected|not correct|shouldn't|should not|must not|contrary to|not what)\b",s,re.I):return -1
    pos=list(POS.finditer(s));neg=list(NEG.finditer(s))
    if pos and neg:return 1 if pos[-1].start()>neg[-1].start()else -1
    return int(bool(pos))-int(bool(neg))


def parse_lit(s):
    s=re.sub(r"^Out\[\d+\]:\s*","",s.strip())
    if not s or len(s)>2600:return False,None
    try:
        v=ast.literal_eval(s)
        if isinstance(v,(str,int,bool,tuple,list,dict,float,bytes,type(None)))and len(repr(v))<=2600:return True,v
    except (ValueError,TypeError,SyntaxError,RecursionError,OverflowError):pass
    return False,None


def parse_nodes(s):
    try:return ast.parse(textwrap.dedent(s.strip("\n"))).body
    except (SyntaxError,ValueError,RecursionError):return []


def blocks(s):
    parts=[]
    fenced=[]
    for m in FENCE.finditer(s):
        start=m.start(3)
        parts.append((start,m[2].strip().lower(),textwrap.dedent(m[3]).strip("\n")))
        fenced.append(m.span())
    for m in INLINE.finditer(s):
        if not any(a<=m.start()<b for a,b in fenced)and "("in m[1]:parts.append((m.start(1),"inline",m[1]))
    for m in re.finditer(r"(?m)^(?:(?:[ \t]{4,}|\t|>>> |In \[\d+\]: ).*(?:\n|$))+",s):
        if not any(a<=m.start()<b for a,b in fenced):parts.append((m.start(),"indent",textwrap.dedent(m[0]).rstrip()))
    if ">>>"in s and not any(">>>"in m[2]and m[1]!="indent"for m in parts):
        for m in re.finditer(r"(?m)^ *>>> .*",s):
            if any(a<=m.start()<b for a,b in fenced):continue
            nxt=s.find("\n>>>",m.end())
            parts.append((m.start(),"prompt",s[m.start():min(m.end()+500,nxt if nxt>0 else len(s))].rstrip()))
    for m in re.finditer(r"(?m)^(?:from [\w.]+ import |import \w|assert |[a-zA-Z_]\w*\s*=\s*\w+[.(]|print\().*$",s):
        if not any(a<=m.start()<b for a,b in fenced):parts.append((m.start(),"line",m[0]))
    return sorted(parts)[:60]


def scope(s,index):
    prefix=s[:index]
    return re.sub(r"[\x60~#*:>_]+"," ",prefix[-250:]).strip()[-200:]


def cells(body):
    if any(PROMPT.match(x)for x in body.splitlines()):
        cmd=None
        output=[]
        for line in body.splitlines():
            match=PROMPT.match(line)
            if match:
                if cmd:yield cmd,"\n".join(output)
                cmd=match[1]
                output=[]
            elif cmd and re.match(r"^\s*\.\.\.\s",line):cmd+="\n"+line.lstrip()[4:]
            elif cmd:output.append(line)
        if cmd:yield cmd,"\n".join(output)
    else:
        body=textwrap.dedent(body)
        nodes=parse_nodes(body)
        if nodes:
            lines=body.splitlines()
            for n in nodes:yield "\n".join(lines[n.lineno-1:n.end_lineno]),""
        else:
            for line in body.splitlines():
                line=line.strip()
                if line and len(line)<1600 and parse_nodes(line):yield line,""


def defs(n):
    if isinstance(n,ast.ImportFrom):return {a.asname or a.name for a in n.names}
    if isinstance(n,ast.Import):return {a.asname or a.name.split(".")[0]for a in n.names}
    if isinstance(n,(ast.ClassDef,ast.FunctionDef)):return {n.name}
    return {t.id for t in ast.walk(n)if isinstance(t,ast.Name)and isinstance(t.ctx,ast.Store)}


def uses(n):
    return {t.id for t in ast.walk(n)if isinstance(t,ast.Name)and isinstance(t.ctx,ast.Load)}


def repository(files):
    available=modules(files)
    exports={}
    for name,(path,_) in sorted(available.items(),key=lambda kv:(kv[0].count("."),kv[0])):
        for symbol in re.findall(r"^(?:def|class)\s+([a-zA-Z]\w*)",files[path],re.M):
            exports.setdefault(symbol,name)
        for symbol in re.findall(r"^from [.\w]+ import ([a-zA-Z]\w*)\s*$",files[path],re.M):
            exports.setdefault(symbol,name)
    return roots(available),exports


def arrange(statements,expr,index):
    """Minimal dataflow ancestors in source order. Keep calls on objects used later."""
    primary,exports=index
    todo=uses(expr)
    chosen=[]
    for node in reversed(statements):
        assigned=defs(node)
        if assigned&todo or (isinstance(node,ast.Expr)and isinstance(node.value,ast.Call)
              and isinstance(node.value.func,ast.Attribute)and uses(node.value.func.value)&todo):
            chosen.append(ast.unparse(node))
            todo=(todo-assigned)|uses(node)
    inferred=[]
    import builtins
    for name in sorted(todo):
        if name in primary:inferred.append("import "+name)
        elif name not in vars(builtins)and name in exports:inferred.append(f"from {exports[name]} import {name}")
    return "\n".join(inferred+chosen[::-1])


@dataclass
class Event:
    setup:str
    expr:str
    evidence:str
    index:int
    role:int
    kind:str
    output:str
    comment:str
    is_assert:bool


def events(s,index):
    context=[]
    seen=set()
    for pos,kind,body in blocks(s):
        prefix=scope(s,pos)
        role=polarity(prefix[-125:])
        if FIX.search(prefix[-90:]):continue
        support=context.copy()
        for src,reply in cells(body):
            nodes=parse_nodes(src)
            if len(nodes)!=1:continue
            n=nodes[0]
            text=src.split("#",1)[1].strip()if "#"in src else ""
            assertion=isinstance(n,ast.Assert)
            if isinstance(n,ast.With) and len(n.body)==1 and isinstance(n.body[0],ast.Expr):
                text=ast.unparse(n.items[0].context_expr)+" "+text
                n=n.body[0]
            if isinstance(n,(ast.Assert,ast.Assign,ast.AnnAssign,ast.Expr)):
                x=n.test if assertion else n.value
                if isinstance(x,ast.Call)and isinstance(x.func,ast.Name)and x.func.id=="print" and len(x.args)==1:x=x.args[0]
                if isinstance(x,ast.Name):
                    for prev in reversed(support):
                        if isinstance(prev,ast.Assign) and x.id in defs(prev):
                            x=prev.value
                            break
                if isinstance(x,(ast.Call,ast.Compare,ast.Subscript,ast.BoolOp,ast.BinOp,ast.UnaryOp,ast.Attribute,ast.Tuple,ast.ListComp)):
                    env=arrange(support,x,index)
                    expr=ast.unparse(x)
                    ident=(env,expr,role,text,reply)
                    if ident not in seen:
                        seen.add(ident)
                        yield Event(env,expr,prefix,pos,role,kind,reply.strip(),text,assertion)
            if isinstance(n,(ast.ImportFrom,ast.Import,ast.Assign,ast.AnnAssign,ast.ClassDef,ast.FunctionDef))or (
               isinstance(n,ast.Expr)and isinstance(n.value,ast.Call)and isinstance(n.value.func,ast.Attribute)):
                support.append(n)
                if isinstance(n,(ast.ImportFrom,ast.Import,ast.Assign,ast.AnnAssign,ast.ClassDef,ast.FunctionDef)):context.append(n)
