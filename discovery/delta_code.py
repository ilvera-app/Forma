"""Candidate vocabulary and public-effect simulator. No benchmark or task identities."""
from discovery.delta_rules import *
from discovery.joint_python import mutations,patch
from discovery.joint_guest import restricted
from functools import lru_cache
import warnings,random
def tokenize_line(s):
    try:return [t.string for t in tokenize.generate_tokens(io.StringIO(s).readline)
         if t.type not in [tokenize.COMMENT,tokenize.NEWLINE,tokenize.NL,tokenize.ENDMARKER,tokenize.INDENT,tokenize.DEDENT]]
    except (SyntaxError,tokenize.TokenError):return []

def suggestions(src,begin,rules):
    lines=src.splitlines(keepends=True)
    offset=0
    for j,line in enumerate(lines):
        start=offset+len(line)-len(line.lstrip())
        offset+=len(line)
        if start<begin or len(line)>155:continue
        txt=line.strip()
        if not txt or txt.startswith(("#","def ","@","import ","from ","class ")):continue
        seq=tokenize_line(txt)
        if not seq:continue
        for new,score in rules.predict(seq,5):
            yield dict(lo=start,hi=start+len(txt),text=code(new),op="induced",line=j+1,weight=min(1.3,.5+.18*math.log1p(score)))
    # Rebind expressions and callable names already demonstrated by this very program.
    tree=ast.parse(src)
    exprs=defaultdict(set)
    offsets=[0]
    for line in lines:offsets.append(offsets[-1]+len(line))
    def loc(n,end=False):
        line,col=(n.end_lineno,n.end_col_offset) if end else (n.lineno,n.col_offset)
        return offsets[line-1]+len(lines[line-1].encode()[:col].decode())
    for node in ast.walk(tree):
        if isinstance(node,(ast.Subscript,ast.BinOp,ast.Compare,ast.Constant,ast.Call))and isinstance(getattr(node,"ctx",ast.Load()),ast.Load):
            text=ast.unparse(node)
            if loc(node)>=begin and len(text)<=42:exprs[type(node)].add(text)
    for node in ast.walk(tree):
        if type(node)not in exprs or loc(node)<begin:continue
        if not isinstance(getattr(node,"ctx",ast.Load()),ast.Load):continue
        for replacement in sorted(exprs[type(node)])[:6]:
            if replacement==ast.unparse(node):continue
            yield dict(lo=loc(node),hi=loc(node,True),text="("+replacement+")",line=node.lineno,weight=.72,op="reuse")
def options(src,begin,rules,old=()):
    seen=set()
    def signature(e):return ast.dump(ast.parse(patch(src,[e])))
    seen.add(ast.dump(ast.parse(src)))
    for e in old:
        try:seen.add(signature(e))
        except (ValueError,SyntaxError):pass
    extra=[]
    for e in suggestions(src,begin,rules):
        try:sig=signature(e)
        except (ValueError,SyntaxError):continue
        if sig in seen:continue
        seen.add(sig)
        extra.append(e)
    return sorted(extra,key=lambda e:(-e["weight"],key(e)))[:36]

PUBLIC=r'''
import sys,random,json
def evaluate(code,tests):
    random.seed(421)
    g={}
    bits=[]
    visits=[]
    touched=set()
    calls=0
    def trace(f,e,a):
        nonlocal calls
        if f.f_code.co_filename!="<candidate>":return None
        calls+=1
        if calls>3500:raise TimeoutError()
        if e=="line":touched.add(f.f_lineno)
        return trace
    try:
        sys.settrace(trace)
        exec(compile(code,"<candidate>","exec"),g)
        touched.clear()
        for test in tests:
            try:exec(test,g);bits.append(1)
            except Exception:bits.append(0)
            visits.append(sorted(touched))
            touched.clear()
            if calls>3500:break
        return [bits,visits] if len(bits)==len(tests) else None
    except BaseException:return None
    finally:sys.settrace(None)
print("DELTA-"+json.dumps([evaluate(*p) for p in PAIRS]))
'''
def execute(pairs):
    if not pairs:return []
    out=restricted("PAIRS="+repr(pairs)+"\n"+PUBLIC)
    if out:
        try:
            res=json.loads(out.split(b"DELTA-")[-1])
            if len(res)==len(pairs):return res
        except ValueError:pass
    if len(pairs)==1:return [None]
    n=len(pairs)//2
    return execute(pairs[:n])+execute(pairs[n:])
