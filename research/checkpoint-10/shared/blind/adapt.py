from family import *
def fresh(seed,n,known):
    rng=random.Random(seed)
    rows=[]
    while len(rows)<n:
        a=rng.randint(2,32);p=rng.randrange(a);k=rng.randrange(7)
        key=(a,p,rng.randint(0,a),k,rng.randint(0,k),bool(rng.randrange(2)),bool(rng.randrange(2)),rng.randrange(p,a))
        if key in known:continue
        known.add(key);rows.append(history(key,len(rows)%2))
    return np.array(rows)
if __name__=='__main__':
    known={tuple(k) for tag in ('dev','eval') for _,k,*_ in json.loads((D/(tag+'.json')).read_text())}
    A=fresh(82211,1500,known);B=fresh(912022,1500,known)
    base=Families(json.loads((D/'families.json').read_text()))
    m=base
    saved=[];miss=[];overflow=0
    for i,r in enumerate(A):
        c=Counter(map(int,r));v=m.encode(c)
        if v is None:
            new=Families(m.groups+[sorted(c)])
            if new.starts[-1]>=2**40-1:
                overflow+=1;continue
            miss.append((i,len(c),new.starts[-1]))
            m=new;v=m.encode(c)
        saved.append((v,c))
    for v,c in saved:assert m.decode(v)==dict(c)
    print('added',miss,'overflow',overflow,'redecoded',len(saved),'dictionary bytes',sum(2*len(s)+1 for s in m.groups))
    for label,rows in [('stream',A),('fresh',B),('old',np.load(D/'eval.npz')['rows'])]:
        print(label,len(rows),'before',check(base,rows,5),'after',check(m,rows,5))
        for r in rows:
            c=Counter(map(int,r));v=base.encode(c)
            if v is not None:assert m.encode(c)==v and m.decode(v)==dict(c)
    (D/'expanded.json').write_text(json.dumps(m.groups))
