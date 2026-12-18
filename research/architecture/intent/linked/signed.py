from reader import *
from evaluate import link_data
from collections import Counter
import json,re


def history():
    data,labels,_=link_data()
    # Align to archive order.
    add=[]
    gold=[]
    for line in (I/'assurance/guards.txt').read_text(encoding='utf-8').splitlines():
        _,f,g,s=line.split('|')
        add.append((['Lotus','Aspen','Cedar'],int(f),s))
        gold.append(set(g.split()))
    data[312:312]=add
    labels[312:312]=gold
    return data,labels


def grade(rows,labels):
    scores={}
    for mode in ('previous','candidate','possible'):
        c=Counter(exact=0,lost=0,reversed=0,extra=0,contradictions=0,missing_positive=0,invented_positive=0)
        for row,gold in zip(rows,labels,strict=True):
            actual=set(row[mode] if mode=='possible' else row[mode]['proposal'])
            c['exact']+=int(actual==gold)
            c['lost']+=sum('!' in edge for edge in gold-actual)
            c['extra']+=sum('!' in edge for edge in actual-gold)
            c['reversed']+=sum('!' in e and e.replace('!','') in actual for e in gold-actual)
            c['contradictions']+=int(any('!' in e and e.replace('!','') in actual for e in actual))
            c['missing_positive']+=sum('!' not in e for e in gold-actual)
            c['invented_positive']+=sum('!' not in e for e in actual-gold)
        scores[mode]=dict(c)
    agreed=[(r,y) for r,y in zip(rows,labels,strict=True) if not r['review']]
    scores['agreement']=dict(count=len(agreed),wrong=sum(set(r['candidate']['proposal'])!=y for r,y in agreed),
                             lost=sum(sum('!' in z for z in y-set(r['candidate']['proposal'])) for r,y in agreed))
    return scores


if __name__=='__main__':
    data,labels=history()
    trained={tuple(unmark(t)[0]) for _,_,t,_ in json.loads((D/'effects-training.json').read_text())}
    overlap=[i for i,(_,_,text) in enumerate(data) if tuple(words(text)) in trained]
    print('overlap',overlap,flush=True)
    reader=Reader()
    out=[reader.signed(*x) for x in data]
    previous=json.loads((I/'assurance/review-evidence.json').read_text())
    for example,record,row in zip(data,previous,out,strict=True):
        assert record.pop("text")==example[2] and row['previous']==record
    scores=grade(out,labels)
    print(scores)
    (D/'signed-development.json').write_text(json.dumps(dict(overlap=overlap,scores=scores,rows=out),indent=1))
