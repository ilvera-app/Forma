"""Live advisory replay including the learned preference model and separately sourced tests."""
from architecture import D,I,SCOPE,decide,pack,torch
from check_pairs import apply,readers
import sys,json,time,random,tempfile,math,psutil,warnings
from collections import Counter
from pathlib import Path
sys.path.insert(0,str(I/'independent'))
from opinion import Opinion,items,ground,record,select,key
from inputs import RAW,sha
from reader import Reader,restore,interpret
from inquiry import issue,revise
from decision import Journal,copy_store,M,fingerprint,reject
from witness import probe
from partner import partner
from recount import label_names,groups,fetch
from replay import CODES
warnings.filterwarnings('ignore',category=SyntaxWarning)
RULES={'personal':3,'timed':1,'shared':15,'clarify':0}


class Joint:
    def __init__(self):
        self.advisor=Opinion()
        self.behavior=ground()
        self.version=sha(RAW/'human-preference-alignment.jsonl.gz')
        self.reader=Reader()
        self.reader.effects.load_state_dict(torch.load(I/'linked/cross-effects.pt',
                                                weights_only=True,map_location='cpu'))
        self.old=restore()
        self.scope=readers()

    def compare(self,r):
        uid,kind,a,b,brief=r
        value=self.advisor.compare(kind,a,b,brief)
        observed=record(self.behavior.get(uid,{}),value,self.version)
        receipt=key(observed)
        opinion=select(value,observed,self.version,receipt)
        return dict(case=uid,proposal=value,source=receipt,consequence=opinion,permission=None)

    def query(self,turn):
        if 'focus' in turn:
            args=turn['names'],turn['focus'],turn['text']
            live=self.reader.signed(*args)
            first=interpret(self.old,self.reader.encoder,*args)
            graphs=dict(original=live['previous']['proposal'],first=first['proposal'],
                        revised=live['candidate']['proposal'])
            result=issue(turn,'signed',graphs)
            return dict(inquiry=result,predicted=graphs['revised'],unresolved=live['previous']['unresolved'],permission=None)
        from features import words
        vec=self.reader.encoder.embed([words(turn['text'])])
        values=apply(self.scope,*pack(vec))
        choices={k:CODES[decide(p[0])] for k,p in values.items()}
        result=issue(turn,'receipt',choices)
        return dict(inquiry=result,predicted=choices['paired'],unresolved=[],permission=None)


def situations():
    result=[]
    for j,(names,foc,text,_) in enumerate(label_names()):
        result.append(('signed',dict(project='signed',revision='saved',user='fixture',turn=str(j),
                                     names=names,focus=foc,text=text)))
    for group,cohort in groups().items():
        for j,(_,text) in enumerate(cohort):
            result.append(('receipt',dict(project=group,revision='saved',user='fixture',turn=str(j),text=text)))
    result.extend(('opinion',item) for item in items())
    return result


def stream(reader,inputs,db_path,times):
    copy_store(M/'connected.sqlite',db_path)
    j=Journal(db_path)
    hashes=[]
    outputs=[None]*len(inputs)
    order=random.Random(920445).sample(range(len(inputs)),len(inputs))
    try:
        j.add('gate','local audit','A',details=fetch('controls.json'))
        for step,i in enumerate(order):
            kind,x=inputs[i]
            started=time.perf_counter_ns()
            if kind=='opinion':
                result=reader.compare(x)
                prompts=[]
            else:
                result=reader.query(x)
                prompts=result['inquiry']['state']['probes']+result['unresolved']
            hashes.append(j.add('proposal','reader',fingerprint(x),interpretations=[],questions=prompts,details=result))
            times[kind].append((time.perf_counter_ns()-started)/1e6)
            outputs[i]=result
            if step==100:j.restart()
        j.restart()
        reject(lambda:j.record(hashes[0],'proposal','reader','stale',questions=[]))
        for i,h in zip(order,hashes,strict=True):
            state=j.db.get(h,'intent4/state')
            assert state['source']==fingerprint(inputs[i][1])
            assert state['details']==outputs[i] and state['permission'] is None
            assert state['hard']==j.original['hard'] and state['project_pending']==j.original['project_pending']
            assert not state['interpretations']
        j.rollback_probe()
        assert len(partner(j))==24
        j.add('gate','local audit','D',details=dict(prospective=False,study='independent',
                                                  comparison_count=sum(k=='opinion' for k,x in inputs)))
        signals=fetch('../closure/signals.json')
        assert len(signals)==120
        for item in signals:
            t=item['truth']
            table=item['table']
            g,trace,status=probe(table,lambda k,i:(str(i),table[t][k]),complete=True,max_errors=1)
            assert g in (None,t)
            j.add('probe','controlled experiment',fingerprint(item),signals=dict(curiosity=True,doubt=False,satisfaction=True),
                  details=dict(source='synthetic witnesses',case=item['index'],hypothesis=g,checks=trace,status=status))
        j.restart()
        return j.history,outputs
    finally:
        j.db.close()


def run():
    assert __debug__
    parent=sha(M/'connected.sqlite')
    timings={k:[] for k in ('receipt','signed','opinion')}
    inputs=situations()
    assert len(inputs)==1477
    model=Joint()
    with tempfile.TemporaryDirectory() as td:
        folder=Path(td)
        history,output=stream(model,inputs,folder/'a',timings)
        print('first run',len(history),flush=True)
        other,again=stream(model,inputs,folder/'b',timings)
        assert history==other and output==again
        assert parent==sha(M/'connected.sqlite')
        copy_store(folder/'a',D/'integrated.sqlite')
    # Open prior decisions and labels after inference, including after both restarts.
    old=fetch('questions.json')
    for j,(_,_,v) in enumerate(old[:552]):
        assert output[j]['inquiry']==v
    scope=fetch('../conditional/paired-output.json')
    for i,r in enumerate(output[552:1272]):
        assert r['predicted']==RULES[scope['paired'][i]['decision']]
    prior={r['id']:r['scores']['model'] for r in fetch('../independent/forecasts.json')}
    tally=Counter()
    for r in output[1272:]:
        assert abs(r['proposal']['margin']-prior[r['case']])<1e-9
        verdict=r['consequence']
        assert verdict['permission'] is None
        if verdict['selection'] is not None:
            assert verdict['selection'] in verdict['passing']
            tally['recommendable_on_tests']+=1
        else:tally['no_executable_selection']+=1
    summary=dict(steps=len(history),twice=True,head=history[-1],matches=len(again),parent=parent,
                 taste=dict(tally),controls=dict(goal=72,partner=24,investigations=120),
                 peak_mib=round(psutil.Process().memory_info().peak_wset/2**20,2),
                 p95_ms={k:round(sorted(t)[math.ceil(.95*len(t))-1],3) for k,t in timings.items()},
                 release=False)
    print(summary)
    (D/'integrated.json').write_text(json.dumps(summary,indent=2))


if __name__=='__main__':run()
