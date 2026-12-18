"""Recreate the earlier baselines from training evidence and compare to their development record."""
from model import *
from develop import score
def run():
    assert __debug__
    source=D/'dev.json'
    model_file=RAW/'comparison.pkl'
    if model_file.exists():raise FileExistsError('do not replace fitted comparison')
    data=sample()
    print('training start',len(data['index']),flush=True)
    t=time.perf_counter()
    model,traces=fit(data,SEEDS)
    print('checking old results',flush=True)
    results=score(model)
    original=load(source)
    assert original['traces']==traces
    assert original['summary']==results['summary'] and original['table']==results['table']
    with model_file.open('xb') as f:pickle.dump(model,f,pickle.HIGHEST_PROTOCOL)
    print('reproduced',sha(model_file),round(time.perf_counter()-t,1),flush=True)
    put(D/'baselines.json',dict(artifact=sha(model_file),score=sha(source),method=sha(D/'model.py')))
if __name__=='__main__':run()
