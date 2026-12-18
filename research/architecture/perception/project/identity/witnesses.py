"""Find distinct lawful histories with exactly the same public observations."""
from fixture import *
def rows(f):return dict(zip(f[1],f[0]))
def changes(before,after):
    a,b=rows(before),rows(after)
    assert a.keys()==b.keys()
    edits=[i for i in a if a[i]!=b[i]]
    assert len(edits)<=1 and all(sum(x!=y for x,y in zip(a[i],b[i]))<=1 for i in edits)
    return edits
def replay(frames):
    first=rows(frames[0])
    reset([first[i] for i in sorted(first)])
    observed=[]
    for j,f in enumerate(frames):
        if j:
            delta=changes(frames[j-1],f)
            i=delta[0] if delta else 1
            post(i,rows(f)[i])
        shot=view(True)
        assert rows(shot)=={k:tuple(v) for k,v in rows(f).items()}
        observed.append(shot[0])
    return observed

def check():
    certificates=[]
    example=None
    for n,record in enumerate(json.loads((D/'cadence.json').read_text())):
        frames=record['frames']
        for a,b in zip(frames,frames[1:]):changes(a,b)
        for i,options in enumerate(record['end']['single']):
            target=frames[0][1][i]
            collision=None
            for t,(xs,ids) in enumerate(frames):
                twin=next((j for j,x in zip(ids,xs) if j!=target and x==xs[ids.index(target)]),None)
                if twin is not None:
                    collision=t,twin
                    break
            assert (collision is None)==(len(options)==1)
            if collision is None:continue
            t,twin=collision
            # Swap the association at the identical frame. If it is the first
            # frame, keep the original starting labels and exchange the futures.
            alt=[[x,ids if k<max(1,t) else [{target:twin,twin:target}.get(j,j) for j in ids]]
                 for k,(x,ids) in enumerate(frames)]
            assert all(a[0]==b[0] for a,b in zip(alt,frames)) and alt[0]==frames[0]
            for a,b in zip(alt,alt[1:]):changes(a,b)
            ends=[z[-1][1].index(target) for z in (frames,alt)]
            assert ends[0]!=ends[1] and set(ends)<=set(options)
            certificates.append(dict(scene=n,start=i,collision=t,other=twin,ends=ends))
            if example is None and 0<t<32 and frames[-1][0][ends[0]]!=frames[-1][0][ends[1]]:
                example=frames,alt,certificates[-1]
    a,b,info=example
    assert replay(a)==replay(b)
    print('alternative histories',len(certificates),'real pair',info,'matching public views',len(a))
    print('collision',a[info['collision']][0][a[info['collision']][1].index(a[0][1][info['start']])],'possible endings',[a[-1][0][j] for j in info['ends']])
    print('different final visible values',sum(1 for c in certificates if vals[c['scene']][c['ends'][0]]!=vals[c['scene']][c['ends'][1]]))
    (D/'witnesses.json').write_text(json.dumps(dict(certificates=certificates,original=a,alternative=b),indent=1))

vals=[s['frames'][-1][0] for s in json.loads((D/'cadence.json').read_text())]
try:check()
finally:
    tmp.cleanup()
    assert manifest()==base
    print('source intact')
