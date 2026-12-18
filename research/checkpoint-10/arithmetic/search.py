"""Candidate programs use only the operator library, arity and development frequencies."""
from base import *
from discover import raw

def vocabulary():
    # Admit only the saved, independently checked nonprimitive operator.
    verified=load('verified.json')
    assert verified['source_hash']==sha((D/'library.json').read_bytes())
    return verified['body']
def evalmacro(e,a,b):
    if e=='a':return a
    if e=='b':return b
    u=evalmacro(e[1],a,b);v=evalmacro(e[2],a,b)
    return raw[e[0]](u,v)
def blind():
    # Uniform draw over primitive-labelled three-node binary trees. Reject trivial signatures.
    rng=random.Random(10112)
    def draw(n):
        if not n:return rng.choice(['a','b'])
        left=rng.randrange(n)
        return [rng.choice(list(raw)),draw(left),draw(n-1-left)]
    u=np.array([i for i in range(-9,10) if i])[:,None]
    v=np.arange(1,11)[None,:]
    with np.errstate(all='ignore'):
        for _ in range(500):
            t=draw(3)
            if 'div' in key(t):continue
            val=evalmacro(t,u,v)
            if val.shape!=(18,10) or len(np.unique(val))<12:continue
            if not np.any(np.diff(val,axis=0)) or not np.any(np.diff(val,axis=1)):continue
            if all(not np.array_equal(val,f(u,v)) for f in raw.values()):return t
    raise AssertionError()
def vocab(mode):
    base=dict(raw)
    if mode=='base':return base
    if mode=='hand':base['new']=operator.mod
    else:
        expr=blind() if mode=='blind' else vocabulary()
        base['new']=lambda a,b:evalmacro(expr,a,b)
    return base
def generator(d,mode,budget):
    # Cost-ordered grammar with a single use of each required input and extra
    # leaves allocated to repetitions or likely literal values.
    pri=load('prior.json')
    ops=list(raw)+([] if mode=='base' else ['new'])
    costs={k:round(-np.log((pri['ops'][k]+1)/sum(pri['ops'].values())),4) for k in ops}
    # Enumerate expression skeletons, then bind most likely constants first.
    literals=list(map(int,pri['literals']))
    leaves=[('v'+str(i),0.) for i in range(d)]+[(k,round(.8-np.log((pri['literals'][str(k)]+1)/sum(pri['literals'].values())),4)) for k in literals]
    # Same proposal pool for all arms, excluding the new instruction for base.
    # Canonicalize commutative children and remove trivial constant subtrees.
    names=['v'+str(i) for i in range(d)]
    def build(op,a,b):
        if a is None or b is None:return
        if isinstance(a,int) and isinstance(b,int):return
        if op in ('add','mul') and str(a)>str(b):a,b=b,a
        if op in ('sub','div','new') and a==b:return
        if op in ('div','new') and b in (0,1):return
        if op=='mul' and (a in (0,1) or b in (0,1)):return
        if op=='add' and (a==0 or b==0):return
        if op=='sub' and b==0:return
        return (op,a,b)
    def score(e):
        if isinstance(e,tuple):return 1.15+costs[e[0]]+score(e[1])+score(e[2])
        return prices[e]
    prices=dict(leaves)
    for name in names:prices[name]=1.4
    bank=set()
    for a,b,o in itertools.product(names,names+literals,ops):
        if set(names).issubset({a,b}):
            bank.add(build(o,a,b));bank.add(build(o,b,a))
    if d<=3:
        for inputs in itertools.product(names+literals,repeat=3):
            if not set(names).issubset(inputs):continue
            a,b,c=inputs
            for f,g in itertools.product(ops,repeat=2):
                bank.add(build(g,build(f,a,b),c));bank.add(build(g,a,build(f,b,c)))
    rng=random.Random(938+d)
    def combine(arguments):
        if len(arguments)==1:return arguments[0]
        k=rng.randrange(1,len(arguments))
        return build(rng.choice(ops),combine(arguments[:k]),combine(arguments[k:]))
    for _ in range(50000):
        args=names.copy()
        for j in range(rng.randint(max(0,4-d),max(0,5-d))):
            args.append(rng.choice(names+literals[:10]))
        rng.shuffle(args)
        bank.add(combine(args))
    bank.discard(None)
    assert len(bank)>=budget
    return sorted(bank,key=lambda t:(round(score(t),5),str(t)))[:budget]

