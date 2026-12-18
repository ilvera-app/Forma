from judge import *
def repair(world,target,episode,budget=4):
    assert episode['accept']
    I=episode['I'];y=list(episode['y'])
    x=world.X[I].copy();e=episode['rule']
    history=[]
    # Only the teacher has access to target syntax. Student receives a point and bit.
    for step in range(budget+1):
        assert np.array_equal(oracle(e,x),y)
        status,q=check(world.d,target,e)
        history.append([e,status,q])
        if status!='refuted' or step==budget:break
        row=np.array([q],object)
        bit=int(oracle(target,row)[0])
        x=np.vstack([x,row]);y.append(bit)
        more=table(world.leaves,x[32:])
        # Pick an exact replacement on all disclosed points. Preserve all old fields.
        guards=np.hstack([world.G[:,I],table(world.guards,x[32:])])
        leaves=np.hstack([world.L[:,I],more])
        wrong=(leaves!=y).astype('f')
        aerr=guards@wrong.T;berr=wrong.sum(1)-aerr
        # Include the degenerate guard where an existing leaf solves all points.
        options=[]
        for j in np.flatnonzero(wrong.sum(1)==0):options.append(world.leaves[j])
        for k,g in enumerate(world.guards):
            left=np.flatnonzero(aerr[k]==0);right=np.flatnonzero(berr[k]==0)
            if len(left) and len(right):
                a=left[world.cost[left].argmin()];b=right[world.cost[right].argmin()]
                options.append(switch(g,world.leaves[a],world.leaves[b]))
        if not options:break
        e=min(options,key=lambda r:len(str(r)))
    return history
def develop():
    source=read(P/'all.json');events=dict(read(ROOT/'events.json'))
    prior=read(ROOT/'provisional.json')
    clean={};logs={}
    for d,items in prior.items():
        w=World(int(d));clean[d]=[]
        for i,e in items:
            h=repair(w,source[i][4],events[i])
            logs[i]=h
            if h[-1][1]=='proved':clean[d].append([i,h[-1][0]])
    print('initial, final',Counter((h[0][1],h[-1][1]) for h in logs.values()),'rounds',Counter(len(h) for h in logs.values()))
    (ROOT/'repairs.json').write_text(json.dumps(logs))
    (ROOT/'memory.json').write_text(json.dumps(clean))
    for k,h in logs.items():
        if len(h)>1 and h[-1][1]=='proved':
            print('example',k,source[k],h);break
if __name__=='__main__':
    with threadpool_limits(limits=1):develop()
