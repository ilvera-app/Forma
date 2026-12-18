"""Post-trial controls. Never fit a model or change baseline results."""
from baseline import Encoder,read,words,support,D,json
from generate import training
from collections import Counter

def evaluate():
    train=training()
    print('identified name and assignment',Counter((any(n.casefold() in words(t) for n in names),bool(y))
                                                  for names,_,t,y in train))
    print('negative collisions',Counter(n for names,_,t,y in train if not y for n in names if n.casefold() in words(t)))
    print('training',Counter((len(x[0]),bool(x[3])) for x in train))
    enc=Encoder()
    bank=support(enc)
    report=json.loads((D/'baseline.json').read_text())
    all_rows=report['message']['cases']+report['combined']['cases']
    vec=enc.embed([words(v['text']) for v in all_rows])
    def run(extra):
        data=[([v['item']]+extra,0,v['text'],None) for v in all_rows]
        return [sorted({str(j)+('!' if sign==2 else '')+task for j,task,sign,*_ in pred})
                for pred in read(data,vec,bank,1)]
    single=run([])
    assert single==[['0'+t for t in x['proposed']] for x in all_rows]
    two=run(['Quartz'])
    assert [[t for t in x if t.startswith('0')] for x in two]==single
    print('unselected predictions',sum(any(t.startswith('1') for t in x) for x in two))
    print('unchanged selected sets',len(single))
    # Keep every text vector, position and focus fixed. Hide exact-name features alone.
    masked=read([(['Quartz'],0,v['text'],None) for v in all_rows],vec,bank,1)
    sets=[sorted({('!' if sign==2 else '')+task for j,task,sign,*_ in pred}) for pred in masked]
    comparison=[]
    for row,pred in zip(all_rows,sets,strict=True):
        comparison.append(dict(**row,hidden=pred))
    (D/'name-control.json').write_text(json.dumps(comparison,indent=2)+'\n')
    for rows in [comparison[:16],comparison[16:]]:
        print('hidden name features',Counter((bool(x['expected']), x['expected']==x['hidden']) for x in rows))
        print('changed',sum(x['hidden']!=x['proposed'] for x in rows))
    for k in ['message','combined']:
        print(k,Counter((bool(x['expected']),any(t.startswith('!') for t in x['proposed'])) for x in report[k]['cases']))
    print('pairs with identical outputs for request and report',sum(single[i]==single[i+1] for i in range(0,16,2)))

if __name__=='__main__':evaluate()
