import os,psutil
psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
for k in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):os.environ[k]='1'
import ast,inspect,random,pathlib,sysconfig,warnings,json,hashlib
import numpy as np
D=pathlib.Path(__file__).resolve().parent
P=inspect.Parameter
Sig=inspect.Signature
train='torch transformers scipy sympy sklearn numpy jax'.split()
test='networkx matplotlib fontTools pydantic rich mpmath narwhals PIL fsspec huggingface_hub joblib pypdf pygments setuptools'.split()
def shapes(pkg):
    base=pathlib.Path(sysconfig.get_paths()['purelib'])/pkg
    files=sorted(base.rglob('*.py'))
    random.Random(12).shuffle(files)
    seen=set()
    for path in files:
        try:root=ast.parse(path.read_bytes())
        except (ValueError,SyntaxError,UnicodeError): continue
        for f in ast.walk(root):
            if not isinstance(f,(ast.FunctionDef,ast.AsyncFunctionDef)):continue
            a=f.args
            n=len(a.posonlyargs)+len(a.args)
            if not a.args or n+len(a.kwonlyargs)>40:continue
            for i in range(len(a.posonlyargs),n):
                if a.args[i-len(a.posonlyargs)].arg in ('self','cls'):continue
                key=(n,len(a.posonlyargs),len(a.defaults),len(a.kwonlyargs),sum(x is None for x in a.kw_defaults),bool(a.vararg),bool(a.kwarg),i)
                if key in seen:continue
                seen.add(key)
                yield key,str(path.relative_to(base)),f.lineno
                if len(seen)>=3000:return

def history(key,shift):
    n,pos,defaults,kw,req,star,extra,t=key
    args=[P('a'+str(i),0 if i<pos else 1,default=P.empty if i<n-defaults else None) for i in range(n)]
    tail=([P('rest',2)] if star else [])+[P('k'+str(i),3,default=P.empty if i<req else None) for i in range(kw)]+([P('extras',4)] if extra else [])
    v=args[t];left=args[:t];right=args[t+1:]
    # Move one parameter to keyword-only. Treat any new name as a changed binding.
    kt=int(star)
    swap=args.copy()
    if t+1<n:
        # Keep required/default positions valid
        swap[t]=v.replace(name=args[t+1].name)
        swap[t+1]=args[t+1].replace(name=v.name)
    versions=[left+[v.replace(name='fresh')]+right+tail,
              left+right+tail,
              [x.replace(kind=0) for x in args[:t+1]]+right+tail,
              left+right+tail[:kt]+[v.replace(kind=3)]+tail[kt:],
              swap+tail,
              [x.replace(default=P.empty) for x in args[:t+1]]+right+tail,
              left+[P('added',1,default=v.default)]+args[t:]+tail,
              args+tail[:kt]+[P('added',3)]+tail[kt:]]
    base=Sig(args+tail); edits=list(map(Sig,versions))
    rng=random.Random(str(key))
    rows=[]
    for j in range(64):
        limit=rng.randint(pos,n) if shift else rng.randint(0,n)
        if shift: limit=min(limit,rng.randint(pos,n))
        limit=max(limit,min(pos,n-defaults))
        a=list(range(limit))
        if star and limit==n and rng.random()<.5:a.append(100)
        b={x.name:i for i,x in enumerate(args+tail) if i>=limit and x.kind in (1,3) and (x.default is P.empty or rng.random()<(.85 if shift else .45))}
        if extra and rng.random()<.5:b['other']=101
        before=base.bind(*a,**b).arguments
        row=0
        for e,s in enumerate(edits):
            try:after=s.bind(*a,**b).arguments
            except TypeError:continue
            row |= (1+2*int(after==before))<<(2*e)
        rows.append(row)
    return rows

if __name__=='__main__':
    warnings.simplefilter('ignore')
    known=set()
    for name,pkgs in [('dev',train),('eval',test)]:
        rows=[];meta=[];shift=[]
        for pkg in pkgs:
            options=list(shapes(pkg))
            random.Random(pkg).shuffle(options)
            # Avoid giving the first package exclusive access to common shapes.
            used=0
            for key,path,line in options:
                if key in known:continue
                # Reserve shapes by stable hash, independent of package ordering.
                if (int(hashlib.sha256(str(key).encode()).hexdigest(),16)%3==0)!=(name=='eval'):continue
                known.add(key)
                rows.append(history(key,False))
                if name=='eval':shift.append(history(key,True))
                meta.append((pkg,key,path,line))
                used+=1
                if used==500:break
            print(name,pkg,used,flush=True)
        np.savez(D/(name+'.npz'),rows=np.array(rows,np.uint16),shift=np.array(shift,np.uint16),pkg=[m[0] for m in meta])
        (D/(name+'.json')).write_text(json.dumps(meta))
