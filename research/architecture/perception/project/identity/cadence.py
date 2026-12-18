from fixture import *
assert hashlib.sha256((D/'follow.md').read_bytes()).hexdigest().upper()==(D/'follow.sha256').read_text().strip()
def single(a,b):
    left=Counter(a)-Counter(b)
    right=Counter(b)-Counter(a)
    if sum(left.values())>1 or sum(right.values())>1:return None
    edges=[{j for j,y in enumerate(b) if x==y or (x in left and y in right)} for x in a]
    # Duplicates may have remained or changed. Remove edges that cannot be realized.
    return feasible(edges)

def enumerated(a,b):
    valid=[p for p in permutations(range(len(a))) if sum(a[i]!=b[j] for i,j in enumerate(p))<=1]
    return [{p[i] for p in valid} for i in range(len(a))] if valid else None

def as_rows(frame):
    return {i:tuple(x) for i,x in zip(frame[1],frame[0])}

def trial(n,scene):
    initial=as_rows(scene['frames'][0])
    reset([initial[i] for i in sorted(initial)])
    frames=[view()]
    for target in scene['frames'][1:]:
        rows=as_rows(target)
        for i,x in sorted(rows.items()):
            post(i,x)
            frames.append(view())
        assert as_rows(frames[-1])==rows
    (a,u),(b,v)=frames[0],frames[-1]
    both=[i for i,x in enumerate(a) if all(l!=r for l,r in zip(x,b[v.index(u[i])]))]
    per={}
    for stride in [8,4,2,1,'single']:
        stream=frames[::1 if stride=='single' else stride]
        chain=[]
        for (x,ix),(y,iy) in zip(stream,stream[1:]):
            if stride=='single':
                g=single(x,y)
                if n in (0,4,8):assert enumerated(x,y)==g
            else:g=feasible(local(x,y))
            assert g and stats(g,ix,iy)['excluded']==0
            chain.append(g)
        end=compose(chain)
        group='fresh' if n<4 else 'repeated'
        totals[stride,group].update(stats(end,u,v))
        totals[stride,'both'].update(stats(end,u,v,both))
        per[stride]=pack(end)
    # Deliberate dropped frames. Count silent failure under a false cadence assumption.
    for (x,ix),(y,iy) in zip(frames[::2],frames[2::2]):
        g=single(x,y)
        if g is None:lost['rejected pages']+=1
        else:lost.update(stats(g,ix,iy))
    return dict(frames=frames,end=per)
totals=defaultdict(Counter)
lost=Counter()
rng.seed(71231)
start=time.perf_counter()
try:
    traces=[trial(n,s) for n,s in enumerate(json.loads((D/'scenes.json').read_text()))]
    for k,c in totals.items():print(*k,dict(c))
    print('missing every other frame',dict(lost))
    (D/'cadence.json').write_text(json.dumps(traces))
finally:
    tmp.cleanup()
    assert manifest()==base
    print('source unchanged, seconds',round(time.perf_counter()-start,2))
