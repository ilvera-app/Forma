"""Build a specification-only inventory from author-written examples, never call the target."""
from .field_owner import *
from .field_checks import claims
from .field_lab import warnings
import ast,collections

def pair(p):
    if p["op"]!="equal":return
    tree=ast.parse(p["expr"],mode="eval").body
    if not isinstance(tree,ast.Call)or tree.keywords or not 1<=len(tree.args)<=3:return
    try:
        args=[ast.literal_eval(x)for x in tree.args]
        value=ast.literal_eval(p["want"])
        if not all(type(v)in (str,int,float,bool,type(None),list,tuple)for v in [*args,value]):return
        if not all(len(repr(v))<=150 for v in [*args,value]):return
        if any(isinstance(v,(list,tuple))and not all(type(z)in (str,int,float,bool)for z in v)for v in [*args,value]):return
        return ast.unparse(tree.func),repr(tuple(args)),repr(value)
    except Exception:return

def collect(repo):
    warnings.simplefilter("ignore")
    if not folder(repo).exists():return
    rev=git(repo,["rev-parse","HEAD"]).decode().strip()
    files=snapshot(repo,rev)
    examples=collections.defaultdict(dict)
    for p in claims(files):
        v=pair(p)
        if v:
            name,x,y=v
            examples[(name,p["setup"],len(ast.literal_eval(x)))][x]=y
    groups=[dict(name=k[0],cases=list(v.items()))for k,v in examples.items()if len(v)>=6 and len(set(v.values()))>=2]
    print(repo,len(groups),sum(len(g["cases"])for g in groups),flush=True)
    seal(BASE/"inventory"/(pin(repo)+".json"),dict(rev=rev,groups=groups))
if __name__=="__main__":
    with concurrent.futures.ThreadPoolExecutor(4)as pool:list(pool.map(collect,REPOS))
