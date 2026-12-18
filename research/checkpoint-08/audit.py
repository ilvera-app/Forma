"""Second, scalar check of the integer oracle and the score layout."""
from bench import *
def scalar(t,x):
    if isinstance(t,int):return t
    if isinstance(t,str):return x[int(t[1:])]
    k,*args=t
    if k=='And':
        for a in args:
            value=scalar(a,x)
            if not value:return value
        return value
    if k=='Or':
        for a in args:
            value=scalar(a,x)
            if value:return value
        return value
    if k=='Not':return not scalar(args[0],x)
    return ops[k](*(scalar(a,x) for a in args))
def run():
    from policy import Protocol,posterior,library
    manifest=json.loads((D/'manifest.json').read_text())
    t=list(rows('templates.jsonl'))
    grid={d:grids(d) for d in range(2,7)}
    count=0;repos=set()
    for i,d,g,h in manifest:
        assert int(sha(g.encode()),16)%5!=0
        repos.add(t[i][0])
        x=grid[d][3]
        ref=[bool(scalar(t[i][-1],v)) for v in x.tolist()]
        assert np.array_equal(ref,oracle(t[i][-1],x)),i
        count+=len(ref)
    print('scalar checks',count,'repositories',len(repos))
    for d,gr in grid.items():assert len({tuple(a) for x in gr for a in x})==1792
    print('screen probe and score rows disjoint per dimension')
    lookup={(i,r,n):z for i,r,n,z in rows('results.jsonl')}
    summary=collections.defaultdict(list);owners=collections.defaultdict(set)
    for i,d,g,h in manifest:
        a=lookup[i,0,16];b=lookup[i,1,16]
        for r in [a,b]:
            summary[d].append([r[m][0] for m in ['random','space','cover','uncertain','impact','trees']])
        owners[d].add(g)
    for d in sorted(summary):print('dimension',d,'owners',len(owners[d]),'task avg',np.round(np.mean(summary[d],axis=0),5))
    diff=sorted((z['impact'][0]-z['uncertain'][0],i) for (i,r,n),z in lookup.items() if r==0 and n==16)
    for delta,i in [*diff[:2],*diff[-2:]]:
        print('example',round(delta,5),i,ascii(t[i])[:400])
    # Recreate sampled transcripts with access limited to an answer callback.
    dims={i:d for i,d,g,h in manifest}
    tested=0
    for j,(i,r,m,seq) in enumerate(rows('transcripts.jsonl')):
        if j%137:continue
        d=dims[i];x=grid[d][r+1];test=grid[d][-1];engine=Protocol(x)
        actual=engine.select(m,lambda k:bool(scalar(t[i][-1],x[k].tolist())))
        assert [list(u) for u in actual]==seq
        p=posterior(engine.h,seq[:16])@library(test)
        y=oracle(t[i][-1],test)
        assert abs(np.mean((p.astype(float)-y)**2)-lookup[i,r,16][m][0])<1e-6
        tested+=1
    print('policy replays',tested)
if __name__=='__main__':run()
