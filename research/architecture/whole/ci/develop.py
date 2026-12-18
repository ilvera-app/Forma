"""Development only. All selection within fit/dev. No qualification access."""
from model import *
from evaluation import grade,combined

def score(model):
    table={}
    for project in load(D/'bundles.json')['dev']:
        arr=forecast(model,project)
        table[project]=grade(project,arr,PROBABILITIES)
    return dict(summary=combined(table),table=table)

def run():
    assert __debug__
    for split in ['fit','dev']:
        for k in load(D/'bundles.json')[split]:
            if not (VIEWS/k/'view.json').exists():raise RuntimeError('missing views '+k)
    start=time.perf_counter()
    x=sample()
    print('training',len(x['x']),len(x['index']),len(x['pairs']),len(x['inverse']),flush=True)
    split=time.perf_counter()
    candidate,traces=fit(x,SEEDS)
    end=time.perf_counter()
    print('fit',round(end-split,2),flush=True)
    result=score(candidate)
    done=time.perf_counter()
    metrics=('attention','hit','five','investigate','brier')
    for k,m in result['summary'].items():print(k,*[round(m.get(j,-1),5) for j in metrics])
    total=dict(seeds=SEEDS,summary=result['summary'],table=result['table'],traces=traces)
    put(D/'dev.json',total)
    print('dev',round(done-end,2),flush=True)
    print('peak MiB',round(psutil.Process().memory_info().peak_wset/2**20,2),flush=True)
    print('all',round(done-start,2),flush=True)
if __name__=='__main__':run()
