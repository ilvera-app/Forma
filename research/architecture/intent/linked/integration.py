"""Historical and native-input advisory replay on disposable Chapter 3 copies."""
from second import Revised,inputs,verify
from signed import history,grade
from development import cases,score
from forecast import D,I,disclose
from decision import copy_store,M,Journal,fingerprint,reject
from partner import partner
from witness import probe
from lock import mark
import json,time,math,psutil,random,tempfile,sys
from pathlib import Path

def read(p):return json.loads(p.read_bytes())


def simulate(reader,turns,files,clock):
    copy_store(M/'connected.sqlite',files)
    j=Journal(files)
    order=list(range(len(turns)))
    random.Random(112974).shuffle(order)
    out=[None]*len(order)
    try:
        j.add('gate','local audit','A',details=read(D/'controls.json'))
        for i in order:
            names,f,text=turns[i]
            key='signed' if names else 'receipt'
            started=time.perf_counter()
            if names:
                v=reader.signed(names,f,text)
                row=dict(interpretations=v['candidate']['proposal'],questions=v['disagreement']+v['previous']['unresolved'],
                         details=v)
            else:
                v=reader.receipts(text)
                scope=disclose(v['codes']['joint-cross'])
                row=dict(interpretations=[scope],questions=['scope'] if scope=='clarify' else [],details=v)
            out[i]=v
            j.add('proposal','reader',fingerprint(turns[i]),**row)
            clock[key].append((time.perf_counter()-started)*1000)
        j.restart()
        reject(lambda:j.record(j.history[-2],'proposal','reader','stale',questions=[]))
        for h,i in zip(j.history[1:],order,strict=True):
            state=j.db.get(h,'intent4/state')
            assert state['source']==fingerprint(turns[i]) and state['permission'] is None
            assert state['details']==out[i] and state['hard']==j.original['hard']
        j.rollback_probe()
        assert len(partner(j))==24
        j.add('gate','local audit','D',details=dict(status='pending human evidence',scores=None))
        signals=read(I/'closure/signals.json')
        assert len(signals)==120
        for x in signals:
            t=x['truth']
            table=x['table']
            g,trace,status=probe(table,lambda k,i:(str(i),table[t][k]),complete=True,max_errors=1)
            assert g in (None,t)
            j.add('probe','controlled experiment',fingerprint(x),signals=dict(curiosity=True,doubt=False,satisfaction=True),
                  details=dict(source='synthetic witnesses',case=x['index'],hypothesis=g,checks=trace,status=status))
        j.restart()
        return j.history,out
    finally:
        j.db.close()


def run():
    assert __debug__
    pin=verify()
    parent=mark(M/'connected.sqlite')
    old,labels=history()
    texts,turns=inputs()
    groups=cases()+[[line.split('|',1) for line in (D/f).read_text().splitlines()] for f in ('changesets.txt','wiki.txt')]
    signed=old+[(['Dune','Moss','Coral'],int(j),s) for j,_,s in
                (line.split('|') for line in (D/'dispatch.txt').read_text().splitlines())]+turns
    extra=[[set(s.split('|')[1].split()) for s in (D/name).read_text().splitlines()]
           for name in ('dispatch.txt','branches.txt')]
    all_turns=[(None,None,s) for group in groups for _,s in group]+signed
    assert len(all_turns)==1192
    reader=Revised()
    timings={'signed':[],'receipt':[]}
    with tempfile.TemporaryDirectory() as td:
        root=Path(td)
        first,out=simulate(reader,all_turns,root/'first',timings)
        print('first replay',len(first),flush=True)
        other,again=simulate(reader,all_turns,root/'next',timings)
        assert first==other and again==out
        assert parent==mark(M/'connected.sqlite')
        assert pin==verify()
        copy_store(root/'first',D/'advisory.sqlite')
    stored=read(D/'cross-predictions.json')
    assert stored['signed']==out[-60:]
    assert stored['forecasts']==out[560:640]
    scope=[score(g,[x['codes']['joint-cross'] for x in out[j*80:(j+1)*80]]) for j,g in enumerate(groups)]
    effects=out[640:]
    details=[]
    scores={}
    for title,offset,targets in [('archive',0,labels),('dispatch',432,extra[0]),('branches',492,extra[1])]:
        rows=effects[offset:offset+len(targets)]
        scores[title]=grade(rows,targets)
        for i,(r,y) in enumerate(zip(rows,targets,strict=True)):
            if set(r['candidate']['proposal'])!=y:
                details.append(dict(source=title,index=i,text=signed[offset+i][2],gold=sorted(y),candidate=r['candidate'],
                                    prior=r['previous']['proposal']))
    result=dict(pin=pin,parent=parent,steps=len(first),head=first[-1],matches=len(again),equivalent=True,
                scopes=scope,signed=scores,errors=details,partner=24,investigations=120,release=False,
                p95_ms={k:round(sorted(t)[math.ceil(.95*len(t))-1],3) for k,t in timings.items()},
                peak_mib=round(psutil.Process().memory_info().peak_wset/2**20,2))
    print([x['counts'] for x in scope])
    print({k:s['candidate'] for k,s in scores.items()},result['p95_ms'],result['peak_mib'])
    (D/'integration.json').write_text(json.dumps(result,indent=2))


if __name__=='__main__':run()
