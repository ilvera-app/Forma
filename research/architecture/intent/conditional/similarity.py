"""Use the historical token overlap rule. This diagnostic never changes the original grades."""
from assessment import D,I,groups,read
from overlap import delex,tokens
import json
from collections import defaultdict,Counter

def run():
    training=[t for row in read(D/'pairs.json') for t in row[1:3]]
    indexed={tokens([],t) for t in training}
    raw=[set(delex([],t)) for t in training]
    lookup=defaultdict(set)
    for i,words in enumerate(raw):
        for w in words:lookup[w].add(i)
    tests=groups()
    tests['contrasts']=[]
    source=(I/'assurance/questions.txt').read_text(encoding='utf8').splitlines()
    tests['contrasts']=[line.split('|')[:2] for line in source]+[('clarify',line.split('|')[2]) for line in source]
    forecasts=read(D/'paired-output.json')
    output={}
    k=0
    for name,panel in tests.items():
        counts=Counter()
        close=[]
        for j,(truth,text) in enumerate(panel):
            assert tokens([],text) not in indexed
            test=set(delex([],text))
            # Jaccard >= .8 requires an intersection of at least .8 times the query length.
            candidates=Counter(i for w in test for i in lookup[w])
            if any(5*x>=4*(len(test)+len(raw[i])-x) for i,x in candidates.items()):
                close.append(j)
            else:
                counts['rows']+=1
                counts['clear' if truth!='clarify' else 'unclear']+=1
                for m,rows in forecasts.items():
                    pred=rows[k]['decision']
                    counts[m+'_correct']+=pred==truth
                    counts[m+'_misleading']+=pred not in (truth,'clarify')
            k+=1
        output[name]=dict(overlap=close,remainder=counts)
    assert k==768
    return dict(training=len(training),distinct_tokenizations=len(indexed),panels=output)

if __name__=='__main__':
    assert __debug__
    data=run()
    print(data)
    path=D/'similarity.json'
    if path.exists():assert data==read(path)
    else:path.write_text(json.dumps(data,indent=2))
