from judge import *
import sys
def memories():
    dev=read(P/'all.json')
    proved=read(ROOT/'memory.json')
    modes={}
    for name,file in [('learned','memory'),('raw','provisional'),('first','dev-proved')]:
        modes[name]={int(d):[r for i,r in items] for d,items in read(ROOT/(file+'.json')).items()}
    rng=np.random.default_rng(591)
    modes['matched']={}
    for d in range(2,6):
        group=[e for _,_,_,k,e in dev if k==d]
        modes['matched'][d]=[group[i] for i in rng.permutation(len(group))[:len(proved[str(d)])]]
    modes['old']={d:[] for d in range(2,6)}
    return modes
def project(world,episode,Q,panel):
    I,y=episode['I'],episode['y']
    w,_=posterior(world.H,I,y)
    base=w@panel
    if episode['accept']:
        return base,.5*(base+oracle(episode['rule'],Q))
    return base,base
def seal():
    names=['engine.py','judge.py','repair.py','plan.md','protocol.md','forecast.py','collect_eval.py','memory.json','provisional.json','dev-proved.json','evaluate.py','teach.py']
    (ROOT/'seal.json').write_text(json.dumps({f:digest(ROOT/f) for f in names},indent=2))
def checkseal():
    for f,h in read(ROOT/'seal.json').items():assert digest(ROOT/f)==h
def main():
    checkseal()
    test=read(ROOT/'test.json')
    logs={};scores={};timings=Counter()
    for d in range(2,6):
        Q=grids(d)[2]
        for name,group in memories().items():
            w=World(d,group[d]);panel=table(w.rules,Q)
            modes=['loop']
            if name=='old':modes+=['archive']
            if name=='learned':modes+=['always','random','archive']
            for mode in modes:
                tag=name+'-'+mode
                logs.setdefault(tag,{})
                for i,(_,_,_,k,e) in enumerate(test):
                    if k!=d:continue
                    start=time.perf_counter()
                    episode=feedback(w,e,mode)
                    logs[tag][i]=episode
                    base,forecast=project(w,episode,Q,panel)
                    timings[tag]+=time.perf_counter()-start
                    for key,v in [(tag,forecast),(tag+'-replay',base)]:
                        if key not in scores:scores[key]=np.full((len(test),len(Q)),np.nan)
                        scores[key][i]=v
            print(d,name,'complete',flush=True)
    assert all(np.isfinite(s).all() for s in scores.values())
    (ROOT/'logs.json').write_text(json.dumps(logs))
    (ROOT/'timing.json').write_text(json.dumps(timings))
    np.savez(ROOT/'predictions.npz',**scores)
    (ROOT/'locked.json').write_text(json.dumps({f:digest(ROOT/f) for f in ['test.json','logs.json','timing.json','predictions.npz']},indent=2))
if __name__=='__main__':
    with threadpool_limits(limits=1):
        if '--seal' in sys.argv:seal()
        else:main()
