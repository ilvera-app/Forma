from pathlib import Path
import sys,time
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent/'checkpoint-08'))
from bench import np,json,oracle,grids,rows,collections
from model import Engine
def run():
    manifest=json.loads((D.parent/'checkpoint-08/manifest.json').read_text())
    t=list(rows('templates.jsonl'));engines={};stats=collections.defaultdict(list)
    rng=np.random.default_rng(998)
    start=time.perf_counter()
    for entry in rng.permutation(len(manifest))[:120]:
        i,d,g,h=manifest[entry]
        if d not in engines:
            _,a,b,x=grids(d);engines[d]=[Engine(a,x),Engine(b,x)]
        for m in ['bigfixed','bigblind','guided','fuse']:
            both=True
            for engine in engines[d]:
                y=oracle(t[i][-1],engine.x);z=oracle(t[i][-1],engine.test)
                tick=time.perf_counter()
                seq,out,num=engine.run(m,lambda k:y[k])
                elapsed=time.perf_counter()-tick
                p,s=out[32];acc=np.mean((p>=.5)==z)
                both&=acc==1
                stats[m].append([np.mean((p-z)**2),acc,elapsed,num])
            if both:stats[m+'-perfect'].append(1)
    for m in ['bigfixed','bigblind','guided','fuse']:print(m,np.mean(stats[m],0),len(stats[m+'-perfect']))
    print('seconds',time.perf_counter()-start)
if __name__=='__main__':run()
