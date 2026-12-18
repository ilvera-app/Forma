"""Predict a bounded effect for each interpretation before any reference is accessed."""
from forecasting import D,RAW,Data,propose,proposals,unlabelled,naive,put,sha,load,restore,save_forecast,Interventions,Unsupported
from learn import SEEDS,asprogram
from lesson import POLICIES
from collections import Counter
import numpy as np
import sys,time

ARMS=('parent',*POLICIES)
def practice():
    return {f'{arm}.{seed}':dict(ids=[f'student-{seed}-{arm}'])for arm in ARMS for seed in SEEDS}

def fdir(split):
    p=RAW/('comparison-'+split)
    p.mkdir(exist_ok=True)
    return p
def core():
    return {f:sha(D/f)for f in ('transfer.py','forecasting.py','records.py','impact.py','witness.py','partition.json')}
def verify_meta(split,key,config):
    dest=fdir(split)
    meta=load(dest/(key+'.json'))
    assert meta['config']==config and meta['inputs']==core() and meta['split']==split
    path=dest/(key+('.npz' if config.get('ids')else '-naive.json'))
    assert meta['predicted']==sha(path)
    return meta
def predictions(d,key,config):
    split=d.split
    verify_meta(split,key,config)
    if not config.get('ids'):return load(fdir(split)/(key+'-naive.json'))
    stored=restore(fdir(split)/(key+'.npz'))
    return [asprogram(d,j,row)for j,row in enumerate(stored['code'][:,0,:])]

class Shared:
    def __init__(self,split):
        self.questions,self.tables=unlabelled(split)
        self.memo={}
    def compute(self,programs):
        effects=[]
        # Single public measurement per distinct table/program. Never compare programs from different arms.
        worlds={}
        for q,p in zip(self.questions,programs,strict=True):
            ident=q['table']
            key=(ident,p['sel'],p['agg'],tuple(tuple(v)for v in p['conds']))
            if key not in self.memo:
                try:
                    if ident not in worlds:worlds[ident]=Interventions(self.tables[ident])
                    effect=worlds[ident].predict(p)
                except Unsupported:effect=None
                self.memo[key]=effect
            effects.append(self.memo[key])
        return effects

def generate(split,configs):
    if split=='test':
        from sealed import check_features
        check_features()
    d=Data(split)
    dest=fdir(split)
    effects=Shared(split)
    index={}
    for key,config in configs.items():
        path=dest/(key+'.json')
        if not path.exists():
            started=time.perf_counter()
            if config.get('ids'):
                x,t=propose(d,**config)
                h=save_forecast(dest/(key+'.npz'),x)
                v=[asprogram(d,j,row)for j,row in enumerate(x['code'][:,0,:])]
            else:
                v=naive(d)
                t=dict(wall_s=time.perf_counter()-started)
                fp=dest/(key+'-naive.json')
                put(fp,v);h=sha(fp)
            tick=time.perf_counter()
            impact=effects.compute(v)
            cost=time.perf_counter()-tick
            put(path,dict(key=key,split=split,config=config,inputs=core(),predicted=h,effects=impact,timing=t,transfer_s=cost))
            print(split,key,round(t['wall_s'],2),round(cost,2),sum(x is None for x in impact),flush=True)
        meta=verify_meta(split,key,config)
        assert len(meta['effects'])==d.n
        index[key]=sha(path)
    return index

def verify_predictions(split,configs,signatures):
    assert set(configs)==set(signatures)
    for k,c in configs.items():
        assert signatures[k]==sha(fdir(split)/(k+'.json'))
        verify_meta(split,k,c)

if __name__=='__main__':
    assert __debug__ and sys.argv[1:] in (['practice'],['baseline'])
    cfg=practice() if sys.argv[1]=='practice'else {'naive':{}}
    index=generate('dev',cfg)
    verify_predictions('dev',cfg,index)
    put(D/('dev-'+sys.argv[1]+'-forecasts.json'),index)
