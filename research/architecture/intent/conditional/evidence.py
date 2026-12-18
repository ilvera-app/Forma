"""Advisory counterexamples. Keep evidence independent of the preference to be challenged."""
from integrate import Joint,I,D,RAW,items,sha,key,record,ground,situations,stream,copy_store,M
from integrate import Path,Counter,tempfile,math,psutil,json,sys
P=I/'independent'

def load(p):
    return json.loads(p.read_bytes())

def verify(folder,path):
    for name,value in load(folder/path).items():
        if sha(folder/name)!=value:raise ValueError('artifact changed '+name)

def other_inputs():
    for i,r in enumerate(load(RAW/'transfer-x.json')):
        uid=r['id']
        assert uid==key([i,{k:v for k,v in r.items() if k!='id'}])
        yield uid,'code',*r['choices'],r['instruction']

def index():
    # Build once, from fixed paired artifacts and the independent execution records.
    verify(P,'locked.json')
    verify(P,'transfer-lock.json')
    verify(P,'behavior-lock.json')
    verify(D,'paired-lock.json')
    verify(D,'locked.json')
    pins=load(P/'challenge-index.json')
    supplement=load(P/'challenge-records.json')
    observed=ground()
    entries={}
    rev=sha(RAW/'human-preference-alignment.jsonl.gz')
    for uid,kind,a,b,brief in items():
        value=record(observed.get(uid,{}),dict(inputs=key([brief,a,b])),rev)
        if value:
            entries[uid]=dict(artifact=value['inputs'],version=rev,source='LBPP full matrix',
                observations=value['outcomes'],original=value['evidence'])
    assert len(entries)==51
    rev=sha(RAW/'correctness-alignment.jsonl.gz')
    for (uid,kind,a,b,brief),obs in zip(other_inputs(),supplement,strict=True):
        assert obs['id']==uid and key(obs)==pins[uid] and uid not in entries
        if obs['status']=='compared':
            entries[uid]=dict(artifact=key([brief,a,b]),version=rev,source=obs['panel'],
                              observations=[[k] for k in obs['outcomes']],original=pins[uid])
    return entries

def contrast(value,evidence,version,expected):
    def answer(status,choices=()):
        return dict(verdict=status,passing=list(choices),selection=choices[0] if len(choices)==1 else None,
                    proof_of_general_correctness=False,permission=None)
    if evidence is None:return answer('unobserved')
    if (value['kind']!='code' or value['inputs']!=evidence.get('artifact') or not expected or
        not version or version!=evidence.get('version') or key(evidence)!=expected):
        return answer('conflicting evidence')
    runs=evidence['observations']
    if (len(runs)!=2 or not all(runs) or len(runs[0])!=len(runs[1])
        or any(set(t)-{'pass','fail'} for t in runs)):return answer('incomplete')
    choices=[i for i,t in enumerate(runs) if 'fail' not in t]
    return answer(['both refuted','one survives these checks','no distinction'][len(choices)],choices)

def pins():
    entries=index()
    files={f:sha(D/f) for f in ('evidence.py','assessment.py','paired-lock.json','../independent/challenge.py',
        '../independent/challenge-records.json','../independent/challenge-index.json',
        '../independent/transfer-lock.json','../independent/transfer-predictions.json','../linked/cross-effects.pt',
        '../linked/controls.json','../closure/signals.json')}
    return dict(files=files,entries={uid:key(r) for uid,r in entries.items()})

class Checked(Joint):
    def __init__(self):
        lock=load(D/'evidence-lock.json')
        if pins()!=lock:raise ValueError('stored model or evidence changed')
        super().__init__()
        self.records=index()
        self.index=lock['entries']
        self.versions={uid:sha0 for sha0,cases in (
            (self.version,items()),(sha(RAW/'correctness-alignment.jsonl.gz'),other_inputs())) for uid,*_ in cases}
        assert len(self.versions)==865
    def compare(self,r):
        uid,kind,a,b,brief=r
        value=self.advisor.compare(kind,a,b,brief)
        observed=self.records.get(uid)
        source=self.index.get(uid)
        decision=contrast(value,observed,self.versions[uid],source)
        return dict(case=uid,proposal=value,source=source,consequence=decision,permission=None)

def test_faults(model):
    checks=0
    for uid,obs in model.records.items():
        proposal=dict(kind='code',inputs=obs['artifact'])
        p=model.index[uid]
        version=model.versions[uid]
        for corrupt in [
            (dict(proposal,inputs='another'),obs,version,p),
            (proposal,obs,'changed',p),
            (proposal,dict(obs,observations=[['pass'],['fail']],original='replaced'),version,p),
            (proposal,obs,version,None),
            (proposal,None,version,p),
            (dict(proposal,kind='visual'),obs,version,p)]:
            answer=contrast(*corrupt)
            assert answer['selection'] is None and answer['permission'] is None
            checks+=1
    return checks

def run():
    model=Checked()
    faults=test_faults(model)
    inputs=situations()+[('opinion',r) for r in other_inputs()]
    times={k:[] for k in ('receipt','signed','opinion')}
    parent=sha(M/'connected.sqlite')
    with tempfile.TemporaryDirectory() as td:
        folder=Path(td)
        history,output=stream(model,inputs,folder/'a',times)
        print(len(history),flush=True)
        other,again=stream(model,inputs,folder/'b',times)
        assert history==other and output==again and parent==sha(M/'connected.sqlite')
        if not (D/'checked.sqlite').exists():copy_store(folder/'a',D/'checked.sqlite')
    # Only open saved predictions and external grades after both runs.
    assert len(output)==2137 and len(history)==2403
    known=load(I/'linked/questions.json')
    for r,(_,_,v) in zip(output[:552],known[:552],strict=True):assert r['inquiry']==v
    scopes=load(D/'paired-output.json')['paired']
    for i,r in enumerate(output[552:1272]):
        assert r['predicted']==dict(clarify=0,personal=3,timed=1,shared=15)[scopes[i]['decision']]
    raw=load(P/'forecasts.json')+load(P/'transfer-predictions.json')['records']
    expected={r['id']:r['scores']['model'] for r in raw}
    y=load(RAW/'transfer-y.json')
    counts=Counter()
    for r in output[1272:]:
        uid=r['case']
        assert abs(r['proposal']['margin']-expected.pop(uid))<1e-8
        decision=r['consequence']
        assert r['permission'] is None and decision['permission'] is None
        counts[decision['verdict']]+=1
        j=decision['selection']
        if j is not None:
            assert decision['passing']==[j]
            if uid in y:
                counts['correctness_selected']+=1
                counts['correctness_wrong']+=j!=y[uid]
            else:counts['lbpp_selected']+=1
    assert not expected
    profile=dict(steps=len(history),matches=len(output),head=history[-1],twice=True,parent=parent,
                 opinions=counts,corruptions_rejected=faults,peak_mib=round(psutil.Process().memory_info().peak_wset/2**20,2),
                 p95_ms={k:round(sorted(t)[math.ceil(.95*len(t))-1],3) for k,t in times.items()},
                 release=False)
    print(profile)
    report=D/'checked.json'
    if report.exists():
        assert all(load(report)[k]==v for k,v in profile.items() if k not in ('p95_ms','peak_mib'))
    else:report.write_text(json.dumps(profile,indent=2))

if __name__=='__main__':
    assert __debug__
    if '--lock' in sys.argv:
        with (D/'evidence-lock.json').open('x') as out:json.dump(pins(),out,indent=2)
    else:run()
