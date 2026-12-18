from base import *
from oracle import good,outcomes,OPS
import ast,subprocess,textwrap,warnings
warnings.simplefilter('ignore')
def convert(e):
    if isinstance(e,ast.BinOp) and type(e.op).__name__ in OPS:
        return [type(e.op).__name__,convert(e.left),convert(e.right)]
    if isinstance(e,ast.Constant) and type(e.value)==int and abs(e.value)<=1024:return e.value
    if isinstance(e,ast.UnaryOp) and isinstance(e.op,ast.USub) and isinstance(e.operand,ast.Constant) and type(e.operand.value)==int and abs(e.operand.value)<=1024:return -e.operand.value
    if isinstance(e,(ast.Name,ast.Attribute,ast.Call,ast.Subscript)):return ast.dump(e)
    raise ValueError()
def signature(e,grid):
    out=outcomes(e,grid)
    if None in out or len(set(out))<4 or max(map(abs,out))>10**14:return None
    return sha(key(out).encode())
def main():
    before=set();owners=set();known=set()
    screens={d:grids(d)[0] for d in range(1,5)}
    for repo,url,line,k,t in old():
        owners.add(repo.split('/')[0].lower())
        for e in walk(t):
            if not good(e):continue
            u,d=normalize(e)
            if d in screens:before.add((d,signature(u,screens[d])))
    sub=subprocess.Popen(['node','source.mjs'],cwd=D,stdout=subprocess.PIPE,creationflags=subprocess.IDLE_PRIORITY_CLASS)
    stats=collections.Counter();records=[]
    rng=random.Random(10191)
    for line in sub.stdout:
        split,repo,src,url=json.loads(line);stats[split]+=1
        owner=repo.split('/')[0].lower()
        if owner in owners:stats['owner overlap (functions)']+=1;continue
        if not src or len(src)>25000:continue
        try:fn=ast.parse(textwrap.dedent(src))
        except (ValueError,SyntaxError,RecursionError):continue
        for n in ast.walk(fn):
            if not isinstance(n,ast.BinOp):continue
            try:e,d=normalize(convert(n))
            except (ValueError,RecursionError):continue
            if d not in screens or not 2<=len(list(walk(e)))<=6:continue
            if key(e) in known:continue
            known.add(key(e));stats['syntax']+=1
            sig=signature(e,screens[d])
            if sig is None:stats['invalid or low variation']+=1;continue
            if (d,sig) in before:stats['old or repeat']+=1;continue
            before.add((d,sig))
            perm=list(range(d));rng.shuffle(perm)
            def permute(v):
                if isinstance(v,list):return [v[0],permute(v[1]),permute(v[2])]
                return v if isinstance(v,int) else 'v'+str(perm[int(v[1:])])
            records.append([split,repo,url,n.lineno,d,permute(e),sig])
    assert sub.wait()==0
    print(stats,'eligible',len(records),'owners',len({r[1].split('/')[0].lower() for r in records}))
    (D/'tasks.jsonl').write_text(''.join(json.dumps(r)+'\n' for r in records))
