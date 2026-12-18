from fixture import *

def scenes():
    records=[]
    counts=defaultdict(Counter)
    skip=Counter()
    for n in range(12):
        size=[0,5,3][n//4]
        def value(i,j,t):return str(rng.randrange(size)) if size else f'v{i}-{j}-{t}'
        items=[[value(i,j,0) for j in range(2)] for i in range(8)]
        reset(items)
        frames=[view()]
        paths=defaultdict(list)
        for t in range(1,5):
            for i,x in enumerate(items):
                j=rng.randrange(2)
                x[j]=value(i,j,t)
                post(i+1,x)
            frames.append(view())
            (a,u),(b,v)=frames[-2:]
            g=local(a,b)
            h=feasible(g)
            assert h==exhaustive(g)
            for name,m in [('local',g),('peel',reduce_links(g)),('all',h),('guess',guess(a,b))]:
                paths[name].append(m)
                counts['step',name].update(stats(m,u,v))
            if t>=2:
                x,ix=frames[-3]
                k=feasible(local(x,b))
                if k is None:skip['inconsistent pages']+=1
                else:
                    skip['accepted pages']+=1
                    skip.update(stats(k,ix,v))
        (a,u),(b,v)=frames[0],frames[-1]
        both=[i for i,x in enumerate(a) if all(l!=r for l,r in zip(x,b[v.index(u[i])]))]
        for name,path in paths.items():
            m=compose(path)
            counts['end',name].update(stats(m,u,v))
            counts['both',name].update(stats(m,u,v,both))
            if name=='all':
                counts['alphabet',size].update(stats(m,u,v))
                assert not stats(m,u,v)['excluded']
        records.append(dict(size=size,frames=frames,edges=[pack(g) for g in paths['all']],end=pack(compose(paths['all'])),both=both))
    for k,v in counts.items():print(*k,dict(v))
    print('one missing view',dict(skip))
    return records

def controls():
    # Both schedules share a visible beginning and end. Each object changes one field.
    start=[('A','1'),('B','2')]
    end=[('A','2'),('B','1')]
    hist=[]
    for order in (end,end[::-1]):
        reset(start)
        a=view(True)
        post(1,order[0])
        mid=view(True)
        post(2,order[1])
        b=view(True)
        hist.append((a,mid,b))
        g=feasible(local(a[0],b[0]))
        assert g==[{0,1},{0,1}]
        via=compose([feasible(local(a[0],mid[0])),feasible(local(mid[0],b[0]))])
        print('twins',a,mid,b,'via',pack(via))
        assert stats(via,a[1],b[1])['correct']==2
    assert hist[0][0]==hist[1][0] and hist[0][-1][0]==hist[1][-1][0] and hist[0][-1][1]!=hist[1][-1][1]
    # Silent swap and detected break.
    reset(start)
    a=view(True)
    post(1,('B','3'))
    post(2,('A','4'))
    b=view(True)
    wrong=feasible(local(a[0],b[0]))
    print('two fields changed',dict(stats(wrong,a[1],b[1])))
    assert stats(wrong,a[1],b[1])['wrong']==2
    post(1,('C','5'))
    assert feasible(local(a[0],view(True)[0])) is None
    reset(start)
    x=view(True)
    assert writer.post('/1/delete').status_code==302
    post(0,start[0])
    y=view(True)
    assert x[0]==y[0] and x[1]!=y[1]
    print('replacement',x,y,'conditional links',pack(feasible(local(x[0],y[0]))))
    w=World([Node('source',param='model'),Node('tuple',(0,))],{0:pack(g)})
    w.commit(w.propose([(0,pack(via))],'intermediate observation available'))
    w.commit(w.propose([(0,pack(g))],'intermediate observation lost'))
    assert World.load(w.dump(),until=1).values[0]==tuple(map(tuple,pack(via)))
    assert World.load(w.dump()).values==w.values
    try:World([Node('source',param='model'),Node('gate',(0,))],{0:True})
    except Reject:pass
    else:raise AssertionError
    return dict(histories=hist,replacement=[x,y],history=json.loads(w.dump()))

start=time.perf_counter()
try:
    records=scenes()
    (D/'scenes.json').write_text(json.dumps(records,indent=1))
    (D/'controls.json').write_text(json.dumps(controls(),indent=1))
finally:
    tmp.cleanup()
    assert manifest()==base
    print('22 source files intact, seconds',round(time.perf_counter()-start,2))
