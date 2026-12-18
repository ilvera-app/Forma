from family import *
if __name__=='__main__':
    dev=np.load(D/'dev.npz')['rows']
    f,g=fit(dev)
    assert f.groups==json.loads((D/'families.json').read_text())
    assert f.starts[-1] < 2**40
    print('slots',f.starts[-1],'fixed dictionary bytes',sum(2*len(s)+1 for s in f.groups))
    known={tuple(k) for tag in ('dev','eval') for _,k,*_ in json.loads((D/(tag+'.json')).read_text())}
    rng=random.Random(82211)
    fresh=[]
    while len(fresh)<1500:
        n=rng.randint(2,32);p=rng.randrange(n);k=rng.randrange(7)
        key=(n,p,rng.randint(0,n),k,rng.randint(0,k),bool(rng.randrange(2)),bool(rng.randrange(2)),rng.randrange(p,n))
        if key in known:continue
        known.add(key);fresh.append(history(key,len(fresh)%2))
    E=np.load(D/'eval.npz')
    r=E['rows']
    for label,rows in [('development',dev),('base',r),('shift',E['shift']),('generated',np.array(fresh)),('mixed',np.c_[r[:,:32],np.roll(r,1,axis=0)[:,32:]])]:
        print(label,len(rows),'unknown patterns',len(set(rows.flatten())-set(g.A)))
        for codec in [f,g]:
            print(type(codec).__name__, 'misses, unsupported, first ids by bytes',[(b,check(codec,rows,b)) for b in (5,6,8)])
        if label=='base':
            c=Counter(map(int,rows[0]));v=f.encode(c)
            print('example',dict(c),v,v.to_bytes(5,'little').hex(),f.decode(v))
        if label=='generated':
            for n in (64,512,2677):
                subset=np.random.default_rng(433).permutation(dev)[:n]
                a,_=fit(subset)
                print('train',n,'families',len(a.groups),'required bits',a.starts[-1].bit_length(),'5 byte misses',check(a,rows,5))
