from bench import D,grids,sha,np,json
from policy import Protocol,library,posterior
import time,collections
from sklearn.tree import ExtraTreeClassifier
names=['random','space','cover','uncertain','impact']
def commit():
    return {f:sha((D/f).read_bytes()) for f in ['plan.md','source.mjs','extract.py','templates.jsonl','bench.py','manifest.json','probes.json','policy.py','run.py','score.py']}
def main():
    before=commit()
    (D/'freeze.json').write_text(json.dumps(before,indent=2))
    manifest=json.loads((D/'manifest.json').read_text())
    probes=json.loads((D/'probes.json').read_text())
    times=collections.Counter();tick=time.perf_counter()
    # Candidate rows and score inputs are disjoint. No scoring answers are loaded in this process.
    with (D/'transcripts.jsonl').open('w') as f:
        for d in range(2,7):
            _,a,b,test=grids(d)
            for rep,x in enumerate((a,b)):
                engine=Protocol(x)
                for i,k,_,_ in manifest:
                    if d!=k:continue
                    y=np.unpackbits(np.frombuffer(bytes.fromhex(probes[str(i)][rep]),dtype='u1'))
                    for m in names:
                        asked=set()
                        def ask(j):
                            assert j not in asked and len(asked)<32
                            asked.add(j);return y[j]
                        start=time.perf_counter()
                        seq=engine.select(m,ask)
                        times[m]+=time.perf_counter()-start
                        assert len(asked)==32
                        f.write(json.dumps([i,rep,m,seq])+'\n')
                print('dimension',d,'repeat',rep,'seconds',round(time.perf_counter()-tick,2),flush=True)
    # Materialize predictions before scoring. Only the passive tree uses in-task fitting.
    from sklearn.ensemble import ExtraTreesClassifier
    records=[json.loads(line) for line in (D/'transcripts.jsonl').read_text().splitlines()]
    with (D/'predictions.bin').open('wb') as out:
        for d in range(2,7):
            _,a,b,test=grids(d)
            ids={i for i,k,g,h in manifest if k==d}
            H=library(test)
            for rep,x in enumerate((a,b)):
                h=library(x)
                for i,r,m,seq in records:
                    if i not in ids or r!=rep:continue
                    start=time.perf_counter()
                    for n in (8,16,32):
                        p=posterior(h,seq[:n])@H
                        out.write(p.clip(0,1).astype('<f4').tobytes())
                    times['readout']+=time.perf_counter()-start
                    if m=='random':
                        start=time.perf_counter()
                        # Extra-randomized tree committee on passive probes.
                        for n in (8,16,32):
                            idx,y=np.array(seq[:n]).T
                            if y.min()==y.max():p=np.full(len(test),y[0])
                            else:
                                p=np.zeros(len(test))
                                for j in range(8):
                                    t=ExtraTreeClassifier(random_state=j+800,max_features=1.0).fit(x[idx],y)
                                    p+=t.predict(test)/8
                            out.write(p.astype('<f4').tobytes())
                        times['passive_trees']+=time.perf_counter()-start
            print('predicted',d,round(time.perf_counter()-tick,2),flush=True)
    assert before==commit()
    print('timings seconds',dict(times))
    hashes={p:sha((D/p).read_bytes()) for p in ['transcripts.jsonl','predictions.bin']}
    (D/'sealed.json').write_text(json.dumps(hashes))
    print('sealed',hashes)
if __name__=='__main__':main()
