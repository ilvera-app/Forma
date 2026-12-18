"""Independent offline recount from historical inputs, saved records, and exact readouts."""
import json,re,hashlib,sqlite3
from pathlib import Path
from collections import Counter
D=Path(__file__).resolve().parent
I=D.parent


def fetch(path):
    return json.loads((D/path).read_bytes())


def digest(data):
    return hashlib.sha256(data).hexdigest()


def key(data):
    return digest(json.dumps(data,ensure_ascii=False,allow_nan=False,sort_keys=True,separators=(',',':')).encode())


def proposals():
    c=sqlite3.connect((D/'advisory.sqlite').as_uri()+'?mode=ro',uri=True)
    records={}
    try:
        for writes, in c.execute("select writes from events where reason='proposal'"):
            identifier=json.loads(writes)['intent4/state']
            data,=c.execute('select data from blobs where id=?',(identifier,)).fetchone()
            assert digest(data)==identifier
            row=json.loads(data)
            assert row['permission'] is None
            records.setdefault(row['source'],[]).append(row['details'])
    finally:
        c.close()
    assert sum(map(len,records.values()))==1192
    assert all(all(v==group[0] for v in group) for group in records.values())
    return {k:g[0] for k,g in records.items()}


def groups():
    paths=['../goals/questions','../repair/questions','../repair/archive2','../assurance/mail',
           '../assurance/tags','../assurance/followup','changesets','wiki','log']
    return {name.split('/')[-1]+str(i):[s.split('|',1) for s in (D/(name+'.txt')).read_text(encoding='utf8').splitlines()]
            for i,name in enumerate(paths)}


def label_names():
    out=[]
    for path,names in [('relations/trial','Willow Copper Flint'),('relations/transfer','Raven Lily Echo'),('relations/mask','Pine Elm')]:
        for line in (I/(path+'.txt')).read_text().splitlines():
            family,focus,labels,t=line.split('|')
            out.append((names.split()[:3 if family=='three' else 2],int(focus),t,labels.split()))
    for name,task,report,request,*_ in fetch('../check/situations.json'):
        out.extend([([name],0,report,[]),([name],0,request,['0'+task])])
    for path,names in [('repair/challenge','Sable Kite Amber'),('repair/clauses2','Fjord Dawn Plum'),
                       ('repair/link_cases','Alder Iris Quartz'),('assurance/guards','Lotus Aspen Cedar'),
                       ('assurance/limits','Birch Clover Flint'),('linked/dispatch','Dune Moss Coral'),
                       ('linked/branches','Indigo Maple Hazel')]:
        for line in (I/(path+'.txt')).read_text().splitlines():
            focus,labels,t=line.split('|')[-3:]
            out.append((names.split(),int(focus),t,labels.split()))
    assert len(out)==552
    return out


def accepted(code,group):
    choices={0:set(),1:{0,6},3:{0,2,6},15:{0,1,2,6,7}}[code].intersection(group)
    return next(iter(choices)) if len(choices)==1 else None


def audit():
    stored=proposals()
    codes={'personal':3,'timed':1,'shared':15,'clarify':0}
    windows=[[0],[1],[2],[3],[4],[5],[0,6],[7],[1,2],[0,1],[0,2],[0,7],[1,7],[2,7],[0,1,2,7]]
    results={}
    for i,(name,cohort) in enumerate(groups().items()):
        result={}
        for mode in ('previous','joint','joint-cross','direct','individual','consensus','all-must-commit'):
            c=Counter(exact=0,ambiguous=0,correct=0,possible=0,false=0)
            extra=Counter(correct=0,possible=0,false=0)
            for k,(truth,text) in enumerate(cohort):
                choices=(stored[key([None,None,text])] if i<8 else log[k])['codes']
                base=choices[mode if mode in choices else 'joint-cross']
                if mode=='all-must-commit' and 0 in choices.values():base=0
                c['ambiguous' if truth=='clarify' else 'exact']+=int(codes[truth]==base)
                for j,group in enumerate(windows):
                    gold=accepted(codes[truth],group)
                    pick=accepted(base,group)
                    if mode in ('consensus','all-must-commit'):
                        if any(v and accepted(v,group)!=pick for v in choices.values()):
                            pick=None
                    count=c if j<7 else extra
                    count['possible']+=int(gold is not None)
                    if pick is not None:count['correct' if pick==gold else 'false']+=1
            result[mode]=dict(seven=dict(c),stress=dict(extra))
        results[name]=result
    ref=fetch('cross-results.json')['receipt']
    end=fetch('log-results.json')['receipts']
    for j,(baseline,modes) in enumerate([(ref,('joint','joint-cross','direct','previous','individual')),
                                         (end,('consensus','joint-cross','joint','previous','individual','direct'))]):
        for mode in modes:
            for field in ('seven','stress'):
                assert list(results.values())[7+j][mode][field]==baseline[mode][field]
    for i,group in enumerate(fetch('integration.json')['scopes']):
        assert group['counts']==list(results.values())[i]['joint-cross']['seven']
    historical=label_names()
    first=fetch('signed-development.json')['rows']+fetch('native-predictions.json')['signed']+[
        dict(candidate=x) for x in fetch('cross-predictions.json')['older']]
    evaluations=[]
    for row,previous in zip(historical,first,strict=True):
        names,f,text,labels=row
        v=stored[key([names,f,text])]
        sets=[v['previous']['proposal'],previous['candidate']['proposal'],v['candidate']['proposal']]
        evaluations.append(dict(interpretations=sets,target=labels,text=text))
    counts={}
    for mode in ('old','first','revised','all_views'):
        c=Counter(exact=0,lost=0,reversed=0,extra=0,review=0,disputed=0)
        for e in evaluations:
            original,first,revised=map(set,e['interpretations'])
            p=dict(old=original,first=first,revised=revised,all_views=original|first|revised)[mode]
            y=set(e['target'])
            c['exact']+=int(p==y)
            c['lost']+=sum('!' in z for z in y-p)
            c['extra']+=sum('!' in z for z in p-y)
            c['reversed']+=sum('!' in z and z.replace('!','') in p for z in y-p)
            c['disputed']+=int(any('!' in z and z.replace('!','') in p for z in p))
            if mode=='all_views':c['review']+=int(original!=first or first!=revised)
        counts[mode]=dict(c)
    return dict(receipt=results,signed=counts),evaluations


log=fetch('log-predictions.json')['predictions']
if __name__=='__main__':
    data,rows=audit()
    for k,b in data['receipt'].items():
        print(k,[(m,s['seven']['correct'],s['seven']['false'],s['stress']['correct'],s['stress']['false'])
                 for m,s in b.items() if m in ('consensus','all-must-commit')])
    print(data['signed'])
    (D/'recount.json').write_text(json.dumps(data,indent=2))
