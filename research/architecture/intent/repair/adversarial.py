"""Forward replay under order changes, same-shape changes and intervention controls."""
from repeated import *
import random,hashlib

def train_view(ask,width):
    samples=[]
    def record(bits):
        x=ask(bits)
        samples.append(x)
        return x
    learned=learn(record,width)
    aligned=[[row for row in rows.values() if tuple(sorted(row))==learned['shape']] for _,rows in samples]
    if learned['shape'] and all(len(a)==1 for a in aligned):
        learned['constant']={col:aligned[0][0][col] for col in learned['shape']
                             if len({a[0][col] for a in aligned})==1}
    else:learned['constant']=None
    return learned

def lookup(schema,mapping,inputs,records,guard):
    hits=scoped_hits(mapping,schema['shape'],inputs,records)
    if guard:
        stable=schema['constant']
        if stable is None:return []
        if any(records[idx].get(k)!=v for idx in hits for k,v in stable.items()):return []
    return hits

def main(seed):
    sessions=[]
    def stage(ask,width):
        data=train_view(ask,width)
        observations=[]
        sessions.append((data,observations))
        return lambda x,rows: observations.append((x,rows))
    bench.checked()
    before=bench.manifest(bench.S)
    with tempfile.TemporaryDirectory() as td:
        root=Path(td)/'app'
        shutil.copytree(bench.S,root,ignore=shutil.ignore_patterns('.git'))
        assert bench.manifest(root)==before
        grade=repeat_fixture.exercise(root,Path(td)/'test.db',stage,seed)
    assert bench.manifest(bench.S)==before
    bench.checked()
    natural=list(range(len(sessions)))
    orders=[natural,sorted(natural,key=lambda i:grade[i]['regime']!='frozen'),
            sorted(natural,key=lambda i:grade[i]['regime']!='missing')]
    for j in range(100):orders.append(random.Random(j+seed).sample(natural,len(natural)))
    # Precompute the cost of each distinct proposed mapping only once.
    cached={}
    report={}
    for mode in ('repeat','constant guard','current and past','never repeat','no history'):
        all_scores=[]
        for order in orders:
            memory=[]
            preds=[]
            for i in order:
                current,cases=sessions[i]
                history=[] if mode=='no history' else memory
                if mode=='current and past' and sum(h['shape']==current['shape'] for h in history)>=2:
                    history=history+[current]
                mapping=select(history,current,'repeat' if mode!='never repeat' else 'union')
                cachekey=(i,tuple(sorted((j,tuple(v)) for j,v in mapping.items())),mode!='repeat')
                if cachekey not in cached:
                    cached[cachekey]=[lookup(current,mapping,v,r,mode!='repeat') for v,r in cases]
                preds.append(cached[cachekey])
                memory.append(current)
            c=Counter(wrong=0,correct=0,withheld=0,miss=0)
            for i,hits in zip(order,preds,strict=True):
                for answer,t in zip(hits,grade[i]['tests'],strict=True):
                    key=('correct' if answer==t['native'] and t['eligible'] else 'wrong') if len(answer)==1 else ('miss' if t['eligible'] else 'withheld')
                    c[key]+=1
            assert sum(c.values())==400
            all_scores.append(dict(c))
        report[mode]=all_scores
        print(mode,'first',all_scores[:2],'wrong max',max(x['wrong'] for x in all_scores),'correct range',
            min(x['correct'] for x in all_scores),max(x['correct'] for x in all_scores))
    (D/f'orders-{seed}.json').write_text(json.dumps(report,indent=2)+'\n')

if __name__=='__main__':main(int(sys.argv[1]))
