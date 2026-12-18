"""Post-scoring equivalence audit for the anonymous integer semantics. No feedback to the learner."""
from harness import *
sys.path.insert(0,str(D))
from audit import parse,scalar,atoms
import z3 as z
def symbolic(t,x):
    if isinstance(t,int):return z.IntVal(t)
    if isinstance(t,str):return x[int(t[1:])]
    k,*args=t
    v=[symbolic(a,x) for a in args]
    if k=='And' or k=='Or':
        val=v[-1]
        for a in v[-2::-1]:
            val=z.If(a!=0,val,a) if k=='And' else z.If(a!=0,a,val)
        return val
    a=v[0]
    if k=='Not':return z.If(a==0,1,0)
    if k=='USub':return -a
    if k=='UAdd':return a
    b=v[1]
    if k=='Add':return a+b
    if k=='Sub':return a-b
    if k=='Mult':return a*b
    if k in ('Lt','Gt','Eq','NotEq','LtE','GtE'):
        return z.If(dict(Lt=a<b,Gt=a>b,Eq=a==b,NotEq=a!=b,LtE=a<=b,GtE=a>=b)[k],1,0)
    if k in ('Mod','FloorDiv') and isinstance(args[1],int) and args[1]>0:
        return a%b if k=='Mod' else a/b
    raise ValueError(k)
def atommap(X):
    a={}
    for i,x in enumerate(X):
        for c in (-16,-4,-1,0,1,2,4,16):
            a[f'x{i}<{c}']=x<c;a[f'x{i}={c}']=x==c
        for j,y in enumerate(X[:i]):
            a[f'x{i}<x{j}']=x<y;a[f'x{j}<x{i}']=y<x;a[f'x{i}=x{j}']=x==y
            a[f'x{i}+x{j}<0']=x+y<0;a[f'x{i}*x{j}>0']=x*y>0
    return a
def rule(s,A):
    if s in A:return A[s]
    if s.startswith('!('):return z.Not(rule(s[2:-1],A))
    tok=',' if s.startswith('op') else ' AND '
    body=s[7:-1] if tok==',' else s[1:-1]
    depth=0
    for j,ch in enumerate(body):
        if ch=='(':depth+=1
        if ch==')':depth-=1
        if depth==0 and body.startswith(tok,j):
            a=rule(body[:j],A);b=rule(body[j+len(tok):],A)
            if tok!=',':return z.And(a,b)
            return z.Or(*[z.And(a==bool(k//2),b==bool(k%2)) for k,v in enumerate(s[2:6]) if v=='1'])
    raise AssertionError(s)
def check(t,d,s):
    x=[z.Int('v'+str(j)) for j in range(d)]
    try:y=symbolic(t,x)!=0
    except ValueError:return 'unsupported',None
    q=rule(s,atommap(x))
    solver=z.Solver();solver.set(timeout=1500,random_seed=9);solver.add(y!=q)
    result=solver.check()
    if result==z.unsat:return 'proved',None
    if result==z.unknown:return 'timeout',None
    m=solver.model();point=[m.eval(v,model_completion=True).as_long() for v in x]
    a,_,names=atoms(np.array([point],object))
    assert bool(scalar(t,point))!=bool(parse(s,dict(zip(names,a)))[0])
    return 'refuted',point
def main():
    data=list(rows('templates.jsonl'));X={d:inputs(d)[-1] for d in range(2,7)}
    lookup={d:dict(zip(atoms(x)[2],atoms(x)[0])) for d,x in X.items()}
    y={i:oracle(data[i][-1],X[d]) for i,d,g,h in json.loads((D/'manifest.json').read_text())}
    stats=collections.defaultdict(dict);cache={};out=[]
    for i,r,m,seq,num,elapsed,names in rows('../checkpoint-09/records.jsonl'):
        if m=='old':continue
        d=data[i][3];s=names[1]
        if not np.array_equal(parse(s,lookup[d]),y[i]):continue
        if (i,s) not in cache:cache[i,s]=check(data[i][-1],d,s)
        status,w=cache[i,s];stats[m][i,r]=status
        out.append([i,r,m,s,status,w])
    (D/'certification.json').write_text(json.dumps(out))
    print('z3',z.get_version_string())
    for m,results in stats.items():
        ids={i for i,r in results}
        both=[i for i in ids if all(results.get((i,r))=='proved' for r in (0,1))]
        print(m,collections.Counter(results.values()),'both sampled perfect',sum((i,0) in results and (i,1) in results for i in ids),'both proved',len(both),'any proved',len({i for (i,r),v in results.items() if v=='proved'}))
        if m=='fuse':
            print('proved examples',[(i,data[i][-1],s) for i,r,k,s,v,w in out if k==m and i in both and r==0][:3])
            print('refutations',[(i,data[i][-1],s,w) for i,r,k,s,v,w in out if k==m and v=='refuted'][:3])
if __name__=='__main__':main()

