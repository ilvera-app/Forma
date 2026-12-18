"""Bounded investigation with explicit assumptions. Independent witness ids are supplied."""
from collections import Counter
import json
from pathlib import Path
D=Path(__file__).resolve().parent

def probe(table,read,*,complete=False,max_errors=None,checked=True,limit=9,rank=True,stop=True):
    if not complete or type(max_errors)!=int or max_errors not in (0,1):
        return None,[],'unsupported assumptions'
    if not table or not table[0] or any(len(row)!=len(table[0]) or any(type(v)!=int or v not in (0,1) for v in row) for row in table):
        return None,[],'invalid model'
    live=list(range(len(table)))
    available=list(range(len(table[0])))
    trace=[]
    used=set()
    for _ in range(min(len(available),4 if checked else limit)):
        if len(live)==1 and stop:break
        def value(k):
            positives=sum(table[h][k] for h in live)
            return positives*(len(live)-positives) if rank else 0
        j=max(available,key=value)
        available.remove(j)
        answers=Counter()
        needed=1+max_errors if checked else 1
        while max(answers.values(),default=0)<needed:
            if len(trace)>=limit:return None,trace,'budget'
            witness,answer=read(j,len(trace))
            trace.append([j,witness,answer])
            if not isinstance(witness,str) or not witness or witness in used or type(answer)!=int or answer not in (0,1):
                return None,trace,'insufficient evidence'
            used.add(witness)
            answers[answer]+=1
        majority=answers.most_common(1)[0][0]
        live=[k for k in live if table[k][j]==majority]
        if not live:return None,trace,'contradiction'
    if len(live)!=1:return None,trace,'ambiguous'
    return live[0],trace,'unique under assumptions'

def run():
    data=json.loads((D/'signals.json').read_text())
    report={}
    for mode in ('single reading','two witnesses'):
        outcomes=[]
        for flip in range(10):
            c=Counter(wrong=0,correct=0,open=0,calls=0)
            for x in data:
                truth=x['truth']
                table=x['table']
                def read(k,index):return str(index),table[truth][k]^int(index+1==flip)
                g,log,status=probe(table,read,complete=True,max_errors=1,checked=mode=='two witnesses')
                assert len(log)<=9
                c['open' if g is None else 'correct' if g==truth else 'wrong']+=1
                c['calls']+=len(log)
            outcomes.append(c)
        report[mode]=outcomes
    assert all(c['wrong']==0 and c['correct']>0 for c in report['two witnesses'])
    subset={}
    for mode in ['retained','no curiosity','no satisfaction']:
        c=Counter(wrong=0,correct=0,open=0,calls=0)
        for x in data:
            t=x['truth']
            g,log,_=probe(x['table'],lambda k,i:(str(i),x['table'][t][k]),complete=True,
                        max_errors=0,limit=4,rank=mode!='no curiosity',stop=mode!='no satisfaction')
            c['open' if g is None else 'correct' if g==t else 'wrong']+=1
            c['calls']+=len(log)
        subset[mode]=c
    report['retained subset']=subset
    blocks=0
    for x in data:
        for reader,coverage,bound in [(lambda k,i:('same',1),True,1),(lambda k,i:(str(i),None),True,1),
                    (lambda k,i:(str(i),0),False,1),(lambda k,i:(str(i),0),True,None)]:
            answer,_,_=probe(x['table'],reader,complete=coverage,max_errors=bound)
            assert answer is None
            blocks+=1
    # Distinct id strings cannot rule out a common faulty feed or an invisible ninth hypothesis.
    deceptive=0
    for x in data:
        truth=x['truth']
        wrong=(truth+1)%len(x['table'])
        decision,_,_=probe(x['table'],lambda k,i:(str(i),x['table'][wrong][k]),complete=True,max_errors=1)
        deceptive+=int(decision is not None and decision!=truth)
    assert deceptive
    report['unsupported withheld']=blocks
    report['correlated false when bound violated']=deceptive
    (D/'witness-results.json').write_text(json.dumps(report,indent=2)+'\n')
    print(subset,blocks,deceptive)
    for mode in ['single reading','two witnesses']:
        print(mode,report[mode][0],sum((Counter(c) for c in report[mode][1:]),Counter()))
if __name__=='__main__':run()
