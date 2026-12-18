"""Adapter for the pinned, small QuixBugs Python functions only. Not a general sandbox."""
import ast,heapq,string,collections,types,sys,copy,math,json,operator
from forma.paths import require,key

def make(source):
    tree=ast.parse(source)
    env={k:getattr(__import__("builtins"),k)for k in
         "len list range isinstance reversed max min enumerate abs int any".split()}
    env.update(heapq=heapq,string=string,Counter=collections.Counter,defaultdict=collections.defaultdict)
    for n in ast.walk(tree):
        if isinstance(n,ast.Name):require(not n.id.startswith("__"),"name")
        if isinstance(n,ast.Attribute):
            require(n.attr in {"extend","heappop","digits","pop","heappushpop","heapify","ascii_uppercase","append","rfind","values"},"attr")
        require(not isinstance(n,(ast.ClassDef,ast.Global,ast.Nonlocal,ast.With,ast.Try,ast.Delete)),"instruction")
    tree.body=[n for n in tree.body if isinstance(n,ast.FunctionDef)]
    main=tree.body[0].name
    def safe(a,b,op):
        if op=="Pow"and (not isinstance(b,(int,float))or abs(b)>32):raise OverflowError()
        if op=="Mult" and isinstance(a,(list,str,tuple)) and isinstance(b,int) and len(a)*abs(b)>10000:raise OverflowError()
        if op=="Mult" and isinstance(b,(list,str,tuple)) and isinstance(a,int) and len(b)*abs(a)>10000:raise OverflowError()
        v={"Pow":operator.pow,"Add":operator.add,"Mult":operator.mul}[op](a,b)
        if isinstance(v,int)and v.bit_length()>16384:raise OverflowError()
        if isinstance(v,(list,tuple,str))and len(v)>10000:raise OverflowError()
        return v
    class Limit(ast.NodeTransformer):
        def visit_BinOp(self,n):
            self.generic_visit(n)
            if isinstance(n.op,(ast.Pow,ast.Mult,ast.Add)):
                return ast.copy_location(ast.Call(ast.Name("_bounded",ast.Load()),[n.left,n.right,ast.Constant(type(n.op).__name__)],[]),n)
            return n
    code=compile(ast.fix_missing_locations(Limit().visit(tree)),"<trial>","exec")
    g=dict(__builtins__=env,_bounded=safe)
    exec(code,g)
    return g[main]

def run(fn,pair,limit=12000):
    args,want=pair
    args=copy.deepcopy(args)
    lines=set()
    count=0
    def trace(frame,event,arg):
        nonlocal count
        if frame.f_code.co_filename!="<trial>":return None
        count+=1
        if count>limit:raise TimeoutError()
        if event=="line":lines.add(frame.f_lineno)
        return trace
    old=sys.gettrace()
    try:
        try:
            sys.settrace(trace)
            val=fn(*args)
            if isinstance(val,types.GeneratorType):val=list(val)
        finally:sys.settrace(old)
        actual=json.loads(json.dumps(val,allow_nan=False))
        ok=key(actual)==key(want) or (type(actual)in (float,int)and type(want)in (float,int)
             and math.isclose(actual,want,rel_tol=1e-5,abs_tol=1e-6))
        return bool(ok),lines,key(actual)
    except Exception as e:return False,lines,type(e).__name__

def mutations(source):
    """Single syntactic changes. All values and variables come from syntax or generic units."""
    tree=ast.parse(source)
    names=sorted({n.id for n in ast.walk(tree)if isinstance(n,ast.Name)and isinstance(n.ctx,ast.Store)}
                |{n.arg for n in ast.walk(tree)if isinstance(n,ast.arg)})
    lines=source.splitlines(keepends=True)
    offsets=[0]
    for line in lines:offsets.append(offsets[-1]+len(line))
    def loc(n,end=False):
        line,col=(n.end_lineno,n.end_col_offset) if end else (n.lineno,n.col_offset)
        return offsets[line-1]+len(lines[line-1].encode()[:col].decode())
    unique=set()
    for n in ast.walk(tree):
        if not hasattr(n,"end_lineno")or not n.end_lineno:continue
        lo,hi=loc(n),loc(n,True)
        raw=source[lo:hi]
        if len(raw)>120:continue
        candidates=[]
        def offer(kind,text,priority=1.):
            if text!=raw:candidates.append((kind,text,priority))
        if isinstance(n,ast.Compare)and len(n.ops)==1:
            for op in [ast.Lt,ast.LtE,ast.Gt,ast.GtE,ast.Eq,ast.NotEq]:
                if type(n.ops[0])!=op:offer("compare/"+op.__name__,"("+ast.unparse(ast.Compare(n.left,[op()],n.comparators))+")",1.3)
        if isinstance(n,ast.BinOp):
            for op in [ast.Add,ast.Sub,ast.FloorDiv,ast.Mod,ast.BitAnd,ast.BitOr,ast.BitXor]:
                if type(n.op)!=op:offer("operator/"+op.__name__,"("+ast.unparse(ast.BinOp(n.left,op(),n.right))+")",1.1)
            for i,arg in enumerate([n.left,n.right]):offer("project/"+str(i),"("+ast.unparse(arg)+")")
        if isinstance(n,ast.AugAssign):
            for op in [ast.Add,ast.Sub,ast.BitAnd,ast.BitOr,ast.BitXor]:
                if type(n.op)!=op:offer("update/"+op.__name__,ast.unparse(ast.AugAssign(n.target,op(),n.value)))
        if isinstance(n,ast.BoolOp):offer("connective","("+ast.unparse(ast.BoolOp(ast.And() if isinstance(n.op,ast.Or)else ast.Or(),n.values))+")")
        if isinstance(n,ast.Constant) and type(n.value)is int:
            for v in dict.fromkeys([0,1,-1,2,n.value+1,n.value-1]):offer("constant/"+str(v),str(v))
        if isinstance(n,ast.Name) and isinstance(n.ctx,ast.Load)and n.id in names:
            for name in names:offer("bind",name,.75)
        if isinstance(n,(ast.Name,ast.Subscript,ast.Call))and isinstance(getattr(n,"ctx",ast.Load()),ast.Load):
            for d in ["+1","-1"]:offer("offset/"+d,"("+raw+d+")",.65)
            if isinstance(n,ast.Call)and len(n.args)>1:
                for i in range(len(n.args)-1):
                    a=list(n.args)
                    a[i],a[i+1]=a[i+1],a[i]
                    offer("swap",ast.unparse(ast.Call(n.func,a,n.keywords)))
        if isinstance(n,ast.Return):
            for name in names+["0","1","[]","True","False","None"]:offer("return","return "+name,.6)
        for kind,replacement,priority in candidates:
            if (lo,hi,replacement)in unique:continue
            unique.add((lo,hi,replacement))
            yield dict(lo=lo,hi=hi,text=replacement,op=kind,line=n.lineno,weight=priority)
def patch(source,edits):
    for e in sorted(edits,key=lambda v:-v["lo"]):
        source=source[:e["lo"]]+e["text"]+source[e["hi"]:]
    return source
