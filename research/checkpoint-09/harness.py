"""No reference answers are needed to run the learner after partitioning."""
from pathlib import Path
import sys,time
D=Path(__file__).resolve().parent
P=D.parent/'checkpoint-08'
sys.path.insert(0,str(P))
from bench import np,sha,collections,rows,json,oracle,grids,prior,valid,random
from model import Engine
methods=['old','bigfixed','bigblind','guided','fuse','chain_replay']
def freeze():
    return {str(p.relative_to(D.parent)):sha(p.read_bytes()) for p in [D/f for f in ['plan.md','model.py','harness.py','qualify.py']]+[P/f for f in ['policy.py','bench.py','templates.jsonl','manifest.json']]}
def inputs(d):
    rng=random.Random(91613+d)
    used={tuple(x) for g in grids(d) for x in g}
    pts=[]
    while len(pts)<768:
        x=tuple(rng.choice([-1,0,0,1,2]) if rng.random()<.30 else rng.randint(-48,48) for _ in range(d))
        if x not in used:pts.append(x);used.add(x)
    a=np.array(pts)
    return a[:128],a[128:256],a[256:]
def partition():
    t=list(rows('templates.jsonl'));dev=json.loads((P/'manifest.json').read_text())
    old=prior();owners={g for _,_,g,_ in dev}
    screens={d:grids(d)[0] for d in range(2,7)}
    X={d:inputs(d) for d in range(2,7)}
    def key(d,y):return d,min(np.packbits(y).tobytes(),np.packbits(1-y).tobytes())
    used={key(d,oracle(t[i][-1],screens[d])) for i,d,g,h in dev}
    assert len(used)==2022
    counts=collections.Counter();records=[];probes={}
    for i,(repo,url,ln,d,e) in enumerate(t):
        g=repo.lower().split('/')[0]
        if int(sha(g.encode()),16)%5!=0:continue
        assert g not in owners
        if d<2 or not valid(e) or set(repo.lower().split('/'))&old:counts['scope']+=1;continue
        v=oracle(e,screens[d]);p=v.mean()
        if min(p,1-p)<.05:counts['extreme']+=1;continue
        k=key(d,v)
        if k in used:counts['overlap']+=1;continue
        used.add(k);records.append([i,d,g,bool(.25<=p<=.75)])
        probes[str(i)]=[np.packbits(oracle(e,x)).tobytes().hex() for x in X[d][:2]]
    print('exclusions',counts,'eligible',len(records),'owners',len({r[2] for r in records}),'balanced',sum(r[3] for r in records),flush=True)
    (D/'manifest.json').write_text(json.dumps(records))
    (D/'probes.json').write_text(json.dumps(probes))
def hashes(files):return {f:sha((D/f).read_bytes()) for f in files}
def main():
    if (D/'freeze.json').exists():raise RuntimeError('Run a reproduction in a clean copy.')
    before=freeze()
    (D/'freeze.json').write_text(json.dumps(before,indent=2))
    partition()
    manifest=json.loads((D/'manifest.json').read_text())
    probes=json.loads((D/'probes.json').read_text())
    tick=time.perf_counter()
    with (D/'forecasts.bin').open('wb') as out,(D/'records.jsonl').open('w') as log:
        for d in range(2,7):
            a,b,test=inputs(d)
            for rep,x in enumerate([a,b]):
                en=Engine(x,test)
                for i,k,g,h in manifest:
                    if k!=d:continue
                    y=np.unpackbits(np.frombuffer(bytes.fromhex(probes[str(i)][rep]),dtype='u1'))
                    for m in methods:
                        seen=set()
                        def ask(j):
                            assert j not in seen and len(seen)<32
                            seen.add(j);return y[j]
                        start=time.perf_counter()
                        if m=='chain_replay':
                            # Read-only ablation. Reuse exactly the fusion sequence, including its labels.
                            scores={}
                            for n in (16,32):
                                ix,v=np.array(seq[:n]).T
                                scores[n]=en.search('guided',ix,v,n//8)[2]()
                            count=0
                        else:
                            seq,scores,count=en.run(m,ask)
                            assert len(seen)==32
                        elapsed=time.perf_counter()-start
                        if m=='old':first=seq[:8]
                        assert seq[:8]==first
                        for n in (16,32):
                            p,rule=scores[n];assert len(p)==512 and np.isfinite(p).all()
                            out.write(p.clip(0,1).astype('<f4').tobytes())
                        log.write(json.dumps([i,rep,m,seq,count,elapsed,[scores[n][1] for n in (16,32)]])+'\n')
                print('slots, pool, seconds',d,rep,round(time.perf_counter()-tick,2),flush=True)
    assert freeze()==before
    (D/'seal.json').write_text(json.dumps(hashes(['manifest.json','probes.json','forecasts.bin','records.jsonl']),indent=2))
if __name__=='__main__':main()
