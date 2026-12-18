"""Post-trial overlap and same-example comparison. Exclusions here never change a frozen score."""
from recount import label_names, groups, fetch, proposals, key, D
from collections import Counter,defaultdict
import json,re


def tokens(names,text):
    names={n.casefold() for n in names}
    slots={}
    parts=re.findall(r"[\w]+(?:-[\w]+)*|[^\w\s]",text.replace("’","'").casefold())
    return tuple(slots.setdefault(x,f"slot{len(slots)}") if x in names else x for x in parts)


def delex(names,text):
    return tuple(x for x in tokens(names,text) if x.isalnum())


def matches(training,test):
    index=defaultdict(set)
    for i,seq in enumerate(training):
        for token in seq:index[token].add(i)
    output=[]
    for test_seq in test:
        a=set(test_seq)
        # Conservative bag of distinct tokens, e.g. may count permuted clauses as overlap.
        near=set()
        for x in a:near.update(index[x])
        score,j=max(((len(a&set(training[i]))/len(a|set(training[i])),i)
                     for i in near),default=(0,None))
        output.append(dict(similarity=score,training_index=j))
    return output


def compare(gold,left,right,include):
    counts=Counter(cases=0,both=0,old_only=0,new_only=0,neither=0)
    for y,a,b,keep in zip(gold,left,right,include,strict=True):
        if keep:
            counts['cases']+=1
            counts[('both' if b==y else 'old_only') if a==y else ('new_only' if b==y else 'neither')]+=1
    return dict(counts)


def run():
    data=proposals()
    labels=label_names()
    out={}
    for start,name,end,train in [(0,'archive',432,'cross-effects-training.json'),
                                 (432,'mercurial',492,'effects-training.json'),(492,'trac',552,'cross-effects-training.json')]:
        raw=fetch(train)
        trainpairs=[(n,t.replace('<','').replace('>','')) for n,_,t,_ in raw]
        exact={tokens([],t) for n,t in trainpairs}
        real={tokens(n,t) for n,t in trainpairs}
        normal=[delex(n,t) for n,t in trainpairs]
        cas=labels[start:end]
        matches_raw=[j for j,(n,f,t,g) in enumerate(cas) if tokens([],t) in exact]
        canonical=[j for j,(n,f,t,g) in enumerate(cas) if tokens(n,t) in real]
        assert not matches_raw
        near=matches(normal,[delex(n,t) for n,f,t,g in cas])
        rows=[data[key([n,f,t])] for n,f,t,_ in cas]
        old=[set(x['previous']['proposal']) for x in rows]
        revised=[set(x['candidate']['proposal']) for x in rows]
        if start==432:
            revised=[set(x['candidate']['proposal']) for x in fetch('native-predictions.json')['signed']]
        targets=[set(s) for n,f,t,s in cas]
        out[name]=dict(raw=matches_raw,canonical=canonical,all=compare(targets,old,revised,[True]*len(cas)),
                       no_canonical=compare(targets,old,revised,[j not in canonical for j in range(len(cas))]),
                       less_similar=compare(targets,old,revised,[x['similarity']<.8 for x in near]),
                       similar=[i for i,x in enumerate(near) if x['similarity']>=.8])
        print(name,out[name]['canonical'],out[name]['all'],out[name]['less_similar'])
    receipts={}
    for i,(name,cohort) in enumerate(groups().items()):
        if i<6:continue
        lessons=fetch('training.json' if i==6 else 'cross-training.json')
        words={tokens([],t) for _,t in lessons}
        assert not any(tokens([],t) in words for _,t in cohort)
        near=matches([delex([],text) for _,text in lessons],[delex([],t) for k,t in cohort])
        receipts[name]=[j for j,row in enumerate(near) if row['similarity']>=.8]
    print(receipts)
    (D/'overlap.json').write_text(json.dumps(dict(signed=out,receipts=receipts),indent=2))


if __name__=='__main__':run()
