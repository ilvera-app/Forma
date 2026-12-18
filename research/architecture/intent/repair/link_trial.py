"""One-shot diagnostic. Compare address selection, no history and nearest-source controls."""
from round2_bind import *
from link_examples import training_links
from link_reader import events,deliver
from generate import training
import hashlib

def cases():
    rows=regressions()+challenge()
    rows.extend((['Fjord','Dawn','Plum'],int(j),s,g.split()) for j,g,s in
                (line.split('|',2) for line in (ROOT/'clauses2.txt').read_text().splitlines()))
    groups=['old']*156+['reports']*16+['first']*40+['second']*40
    for line in (ROOT/'link_cases.txt').read_text().splitlines():
        group,focus,labels,text=line.split('|')
        groups.append(group)
        rows.append((['Alder','Iris','Quartz'],int(focus),text,labels.split()))
    return rows,groups

def score(rows,groups,records):
    result={}
    for mode in ('baseline','learned','nearest','none'):
        preds=[deliver(r,mode) for r in records]
        result[mode]={}
        for name in dict.fromkeys(groups):
            c=Counter(n=0,exact=0,edges_exact=0,open=0,lost=0,reversed=0,extra_veto=0,extra_request=0,missing_request=0,vetoes=0,linked=0)
            for i,(r,g,p) in enumerate(zip(rows,groups,preds,strict=True)):
                if g!=name:continue
                y=set(r[3])
                out=set(p['edges'])
                c['n']+=1
                c['edges_exact']+=int(y==out)
                c['exact']+=int(y==out and bool(p['unresolved'])==(name=='unclear'))
                c['open']+=int(bool(p['unresolved']))
                c['linked']+=int(bool(p['links']))
                c['vetoes']+=sum('!' in z for z in y)
                c['lost']+=sum('!' in z for z in y-out)
                c['missing_request']+=sum('!' not in z for z in y-out)
                c['reversed']+=sum('!' in z and z.replace('!','') in out for z in y-out)
                c['extra_veto']+=sum('!' in z for z in out-y)
                c['extra_request']+=sum('!' not in z for z in out-y)
                if not y and out:c['invented_on_empty']+=1
            result[mode][name]=dict(c)
    return result

def run():
    data,groups=cases()
    assert len(data)==312
    train={tuple(unmark(s)[0]) for _,_,s,_ in training()+list(paired())+list(controls())+list(training_links())}
    overlap=[i for i,(_,_,s,_) in enumerate(data) if tuple(words(s)) in train]
    assert not overlap,overlap
    ex=inputs(data)
    new=[]
    for names,j,text,_ in ex[252:]:
        repl=['Summit','Cobalt','Fern']
        for before,after in zip(names,repl):text=re.sub(r'\b'+before+r'\b',after,text)
        new.append((repl,j,text,None))
    enc=Encoder()
    vec=enc.embed([words(s) for _,_,s,_ in ex+new])
    records=events(ex+new,vec)
    assert records==events((ex+new)[::-1],vec[::-1])[::-1]
    saved=ROOT/'link_predictions.json'
    saved.write_text(json.dumps(records,indent=2))
    predictions=json.loads(saved.read_text())
    main=predictions[:312]
    renamed=predictions[312:]
    assert [r['fallback'] for r in main[:252]]==json.loads((ROOT/'bindings-out.json').read_text())['factor']
    report=score(data,groups,main)
    report['renamed']=score(data[252:],groups[252:],renamed)['learned']
    report['name_changes']=sum(deliver(a,'learned')!=deliver(b,'learned') for a,b in zip(main[252:],renamed))
    report['new_losses']=[]
    for i,((_,_,s,g),r) in enumerate(zip(data,main)):
        old=set(r['fallback'])
        p=deliver(r,'learned')
        lost=sorted(set(g)&old-set(p['edges']))
        if lost:report['new_losses'].append([i,s,lost])
    for m in ['baseline','learned','nearest','none']:
        print(m,{g:(x['exact'],x['lost'],x['open']) for g,x in report[m].items()})
    print('name changes',report['name_changes'],'new losses',len(report['new_losses']))
    (ROOT/'link_results.json').write_text(json.dumps(report,indent=2)+'\n')

if __name__=='__main__':run()
