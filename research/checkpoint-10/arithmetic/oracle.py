from base import *
OPS={'Add':operator.add,'Sub':operator.sub,'Mult':operator.mul,'FloorDiv':operator.floordiv,'Mod':operator.mod}
def good(e):
    if isinstance(e,list):return e[0] in OPS and len(e)==3 and all(good(a) for a in e[1:])
    return (isinstance(e,int) and abs(e)<=1024) or (isinstance(e,str) and e.startswith('v') and e[1:].isdigit())
def value(e,x):
    if isinstance(e,int):return e
    if isinstance(e,str):return x[int(e[1:])]
    return OPS[e[0]](value(e[1],x),value(e[2],x))
def outcomes(e,X):
    out=[]
    for x in X.tolist():
        try:v=value(e,x)
        except ZeroDivisionError:v=None
        out.append(v)
    return out
def prepare():
    # Mask all operator names. Only local inputs, outputs and group labels go to discovery.
    rng=random.Random(101)
    X=[[rng.randint(-64,64),rng.randint(1,32)] for _ in range(32)]
    groups=collections.defaultdict(set)
    origins={}
    for repo,url,line,d,tree in old():
        for op in walk(tree):
            if op[0] not in OPS:continue
            y=tuple(OPS[op[0]](a,b) for a,b in X)
            groups[y].add(repo.split('/')[0].lower())
            origins[y]=op[0]
    save('lessons.json',dict(x=X,lessons=[dict(y=y,owners=len(groups[y])) for y in sorted(groups)]))
    save('teacher.json',[origins[y] for y in sorted(groups)])
if __name__=='__main__':prepare()
