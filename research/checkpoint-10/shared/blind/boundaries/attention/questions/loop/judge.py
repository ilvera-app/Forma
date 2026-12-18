from engine import *
import z3 as z
def symbolic(e,x):
    if isinstance(e,int):return z.IntVal(e)
    if isinstance(e,str):return x[int(e[1:])]
    op,*args=e
    v=[symbolic(t,x) for t in args]
    a=v[0]
    if op in ('And','Or'):
        r=v[-1]
        for q in v[-2::-1]:
            r=z.If(q!=0,r,q) if op=='And' else z.If(q!=0,q,r)
        return r
    if op=='Not':return z.If(a==0,1,0)
    if op=='USub':return -a
    if op=='UAdd':return a
    b=v[1]
    if op=='Add':return a+b
    if op=='Sub':return a-b
    if op=='Mult':return a*b
    if op in ('Lt','Gt','Eq','NotEq','LtE','GtE'):
        return z.If(dict(Lt=a<b,Gt=a>b,Eq=a==b,NotEq=a!=b,LtE=a<=b,GtE=a>=b)[op],1,0)
    if op in ('Mod','FloorDiv') and isinstance(args[1],int) and args[1]>0:
        return a%b if op=='Mod' else a/b
    raise ValueError(op)
def supported(e):
    if not isinstance(e,list):return True
    k,*args=e
    if k in ('Mod','FloorDiv') and not (isinstance(args[1],int) and args[1]>0):return False
    return k not in ('Div','BitAnd','BitOr','BitXor') and all(map(supported,args))
def check(d,target,rule):
    if not supported(target) or not supported(rule):return 'unsupported',None
    x=[z.Int('v'+str(j)) for j in range(d)]
    solver=z.Solver();solver.set(timeout=300,random_seed=31)
    solver.add((symbolic(target,x)!=0)!=(symbolic(rule,x)!=0))
    result=solver.check()
    if result==z.unknown:return 'unknown',None
    if result==z.unsat:return 'proved',None
    point=[solver.model().eval(t,model_completion=True).as_long() for t in x]
    q=np.array([point],object)
    assert oracle(target,q)[0]!=oracle(rule,q)[0]
    return 'refuted',point
def revise(source,provisional,prefix):
    ledger=[];clean={};rollback={}
    for d,items in provisional.items():
        clean[d]=[];rollback[d]=[]
        for i,rule in items:
            assert source[i][3]==int(d)
            status,q=check(int(d),source[i][4],rule)
            ledger.append([i,status,q,rule])
            if status=='proved':clean[d].append([i,rule])
            if status!='refuted':rollback[d].append([i,rule])
    print(prefix,Counter(r[1] for r in ledger),'retained after refutations',sum(map(len,rollback.values())))
    for name,obj in [('ledger',ledger),('proved',clean),('surviving',rollback)]:
        (ROOT/(prefix+name+'.json')).write_text(json.dumps(obj))
    return clean
def read(p):return json.loads(p.read_text())
if __name__=='__main__':
    revise(read(P/'all.json'),read(ROOT/'provisional.json'),'dev-')
