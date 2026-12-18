"""Data owner for human-authored contracts. No implementation or function name sent to learner."""
from .unseen_sources import *
from .field_inventory import pair
from .field_checks import claims
from .field_owner import BAD,admissible
import warnings,ast,collections,copy,random,itertools
WORK=STATE/"specification"
RESULT=HOME/"results/specification"
ORIGINAL=tuple(REPOS)
def prepare(repo):
    warnings.simplefilter("ignore")
    if repo not in fs.REPOS:fs.REPOS.append(repo)
    if not folder(repo).exists():return None
    rev=git(repo,["rev-parse","HEAD"]).decode().strip()
    files=snapshot(repo,rev)
    examples=collections.defaultdict(dict)
    def accept(path,name,setup,args,y):
        subject=path+" "+name
        if not admissible(subject)or BAD.search(subject):return
        if not 1<=len(args)<=3:return
        x=repr(tuple(args))
        if len(x)>220 or len(repr(y))>150:return
        try:ast.literal_eval(x);ast.literal_eval(repr(y))
        except Exception:return
        for a in [*args,y]:
            if isinstance(a,(list,tuple)):
                if not all(type(v)in (int,float,str,bool,type(None))for v in a):return
            elif type(a)not in (int,float,str,bool,type(None)):return
        k=(path,name,setup,len(args))
        examples[k].setdefault(x,set()).add(repr(y))
    for p in claims(files):
        v=pair(p)
        if v:
            name,x,y=v
            accept(p["path"],name,p["setup"],ast.literal_eval(x),ast.literal_eval(y))
    for path,s in sorted(files.items()):
        if "test"not in path.lower()or len(s)>400000:continue
        try:t=ast.parse(s)
        except Exception:continue
        for fn in ast.walk(t):
            if not isinstance(fn,ast.FunctionDef)or not fn.name.startswith("test"):continue
            sources=[{}]
            for deco in fn.decorator_list:
                if not isinstance(deco,ast.Call)or not ast.unparse(deco.func).endswith("parametrize")or len(deco.args)<2:continue
                try:
                    vs=ast.literal_eval(deco.args[0])
                    ns=[w.strip()for w in vs.split(",")]if isinstance(vs,str)else list(vs)
                    rows=ast.literal_eval(deco.args[1])
                    sources=[dict(zip(ns,(row,)if len(ns)==1 else row,strict=True))for row in rows]
                except Exception:continue
            for n in fn.body:
                if not isinstance(n,ast.Assert):continue
                test=n.test
                if isinstance(test,ast.Compare)and len(test.ops)==1 and isinstance(test.ops[0],(ast.Eq,ast.Is)):
                    a,b=test.left,test.comparators[0]
                    if isinstance(b,ast.Call):a,b=b,a
                elif isinstance(test,ast.Call):a,b=test,ast.Constant(True)
                elif isinstance(test,ast.UnaryOp)and isinstance(test.op,ast.Not):a,b=test.operand,ast.Constant(False)
                else:continue
                if not isinstance(a,ast.Call)or a.keywords or not isinstance(a.func,(ast.Name,ast.Attribute)):continue
                name=ast.unparse(a.func)
                if name in ("bool","len","type","repr","isinstance","str","int","list","tuple","sorted","set","dict","float","all","any"):continue
                for env in sources:
                    def val(u):return env[u.id]if isinstance(u,ast.Name)and u.id in env else ast.literal_eval(u)
                    try:accept(path,name,"direct",[val(arg)for arg in a.args],val(b))
                    except Exception:pass
    groups=[]
    for k,data in sorted(examples.items()):
        if len(data)<5 or any(len(v)!=1 for v in data.values()):continue
        pairs=[(x,next(iter(y)))for x,y in sorted(data.items())]
        if len({y for x,y in pairs})<2:continue
        groups.append(dict(path=k[0],name=k[1],cases=pairs))
    return dict(repo=repo,rev=rev,groups=groups)

def build():
    rows=[]
    seen=set()
    used=set()
    for repo in [*ORIGINAL,*EXTRA]:
        g=prepare(repo)
        if not g:continue
        n=0
        for item in g["groups"]:
            # Do not let a repeated test suite enter under another setup.
            pairs=item["cases"]
            if any(key(x)in used for x in pairs):continue
            used.update(key(x)for x in pairs)
            token=key([repo,g["rev"],item["path"],item["name"],pairs])
            rng=random.Random(int(token[:14],16))
            rng.shuffle(pairs)
            cut=min(len(pairs)-2,max(3,len(pairs)*2//3))
            rows.append(dict(repo=repo,rev=g["rev"],uid=token,path=item["path"],name=item["name"],
                 visible=pairs[:cut],hidden=pairs[cut:],new=repo in EXTRA))
            n+=1
        print(repo,n,flush=True)
    public=[dict(uid=r["uid"],visible=r["visible"])for r in rows]
    seal(WORK/"public.json",public)
    seal(WORK/"judge.json",rows)
    seal(RESULT/"data.json",dict(source=sha(__file__),public=key(public),private=key(rows),
         n=len(rows),unseen=sum(r["new"]for r in rows),warm=sum(not r["new"]for r in rows)))
if __name__=="__main__":build()
