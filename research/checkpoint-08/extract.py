"""Only parse the public corpus. Never import or execute the repository code."""
import os,psutil
psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
import json,sys,ast,hashlib,subprocess,textwrap,warnings,time,collections
from pathlib import Path
warnings.simplefilter('ignore')
D=Path(__file__).resolve().parent
def digest(x):return hashlib.sha256(x.encode()).hexdigest()
def template(node):
    symbols={}
    def expr(n):
        if isinstance(n,ast.Constant) and type(n.value) in (bool,int) and abs(n.value)<=1024:return int(n.value)
        if isinstance(n,(ast.Attribute,ast.Name,ast.Call,ast.Subscript)):
            name=ast.dump(n)
            return 'v'+str(symbols.setdefault(name,len(symbols)))
        op=type(getattr(n,'op',None)).__name__
        if isinstance(n,ast.UnaryOp) and op in ['USub','Not','UAdd']:return [op,expr(n.operand)]
        if isinstance(n,ast.BinOp) and op in ['Add','Sub','Mult','Mod','FloorDiv','Div','BitAnd','BitOr','BitXor']:return [op,expr(n.left),expr(n.right)]
        if isinstance(n,ast.BoolOp):return [op,*map(expr,n.values)]
        if isinstance(n,ast.Compare):
            ops=[type(o).__name__ for o in n.ops]
            if not set(ops)<=set('Lt Gt Eq NotEq GtE LtE'.split()):raise ValueError()
            parts=[expr(n.left),*map(expr,n.comparators)]
            vals=[[op,a,b] for op,a,b in zip(ops,parts,parts[1:])]
            return vals[0] if len(vals)==1 else ['And',*vals]
        raise ValueError()
    e=expr(node)
    if not isinstance(e,list) or not 1<=len(symbols)<=6:raise ValueError()
    return len(symbols),e
def main():
    tick=time.perf_counter()
    sub=subprocess.Popen(['node','--max-old-space-size=3000','source.mjs'],cwd=D,stdout=subprocess.PIPE,creationflags=subprocess.IDLE_PRIORITY_CLASS)
    seen=set();counts=collections.Counter();repos=set()
    with (D/'templates.jsonl').open('w',encoding='utf8') as out:
        for i,line in enumerate(sub.stdout):
            repo,code,url=json.loads(line)
            if not code or len(code)>25000:continue
            try:tree=ast.parse(textwrap.dedent(code))
            except (ValueError,SyntaxError,RecursionError):continue
            for n in ast.walk(tree):
                if not isinstance(n,(ast.If,ast.IfExp,ast.While,ast.Assert)):continue
                try:k,e=template(n.test)
                except (ValueError,RecursionError):continue
                key=json.dumps(e,separators=(',',':'))
                if len(key)>300 or key in seen:continue
                seen.add(key);counts[k]+=1;repos.add(repo)
                out.write(json.dumps([repo,url,n.lineno,k,e])+'\n')
    assert sub.wait()==0
    print(i+1,counts,'repos',len(repos),'seconds',round(time.perf_counter()-tick,2))
if __name__=='__main__':main()
