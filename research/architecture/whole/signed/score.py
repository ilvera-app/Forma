"""Commit every primary, removal and comparison before importing reference statements."""
from forecast import *
from sensing import make,ensure,provenance

def method():
    config=cohorts()
    body=load(D/'dev-all.json')
    assert body['models']==config
    check('dev','all',config,body['predictions'])
    code={k:sha(D/k) for k in ('simple.py','forecast.py','evaluate.py','score.py','final.md',
             'source.json','dev-all.json','assessment-all.json','../resampling.py','../releases.py')}
    names={q for li in config.values()for q in li}
    freeze={}
    for name in sorted(names):
        doc=D/(name+'.json')
        row=load(doc)
        assert row['method']==pins()
        digest=sha(SAVE/name/'picked.pt')
        assert digest==row['model']
        freeze[name]=[sha(doc),digest]
    return dict(code=code,fit=pins(),selected=freeze,primary='all-joint',models=config,
                sensor=provenance(),test=sha(RAW/'test-inputs.json'))

def prepare():
    put(D/'method-lock.json',method())
    print('method',sha(D/'method-lock.json'),flush=True)
    make('test')
    ensure('test')
    put(D/'held-input.json',dict(method=sha(D/'method-lock.json'),data=sha(path('test')/'manifest.json')))
def ensure_inputs():
    assert load(D/'method-lock.json')==method()
    assert load(D/'held-input.json')==dict(method=sha(D/'method-lock.json'),data=sha(path('test')/'manifest.json'))
    ensure('test')
def forecast_all():
    ensure_inputs()
    cfg=cohorts()
    predictions=generate('test','held',cfg)
    check('test','held',cfg,predictions)
    put(D/'held-outputs.json',dict(inputs=sha(D/'held-input.json'),predictions=predictions,models=cfg))
def ensure_predictions():
    ensure_inputs()
    body=load(D/'held-outputs.json')
    assert body['inputs']==sha(D/'held-input.json')and body['models']==cohorts()
    check('test','held',body['models'],body['predictions'])
def score():
    ensure_predictions()
    import evaluate
    body=load(D/'held-outputs.json')
    outcomes=evaluate.grade('test','held',body['models'],body['predictions'],'all-joint')
    put(D/'held-assessment.json',outcomes)
    print(outcomes['checks'],outcomes['n'],outcomes['strongest_other'],flush=True)
if __name__=='__main__':
    assert __debug__
    for step in sys.argv[1:]:
        {'lock':prepare,'predict':forecast_all,'verify':ensure_predictions,'score':score}[step]()
