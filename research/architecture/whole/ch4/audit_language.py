"""Independent scoring of the exposed archive. No change to any frozen earlier decision."""
from panels import *
from collections import Counter
import numpy as np
def signed(proposed,labels):
    def one(r,y):
        pred=set(r['direct'])
        gold=set(y)
        extra=pred-gold
        miss=gold-pred
        return dict(n=1,exact=int(pred==gold),lost=sum('!' in k for k in miss),extra=sum('!' in k for k in extra),
           missing_positive=sum('!' not in k for k in miss),invented_positive=sum('!' not in k for k in extra),
           reversed=sum('!' in k and k.replace('!','') in pred for k in miss),
           contradiction=int(any('!' in k and k.replace('!','') in pred for k in pred)))
    c=Counter()
    for r,y in zip(proposed,labels,strict=True):c.update(one(r,y))
    return dict(c)
def old_signed(inputs,labels):
    old=load(I/'linked/integration.json')
    result=[dict(direct=y) for y in labels]
    # Reconstruct the prior for retrospective comparisons only. Its file lists all errors.
    seen=set()
    for e in old['errors']:
        idx={'archive':0,'dispatch':432,'branches':492}[e['source']]+e['index']
        assert idx not in seen and inputs[idx][2]==e['text'] and labels[idx]==sorted(e['gold'])
        seen.add(idx)
        result[idx]=dict(direct=e['candidate']['proposal'])
    observed=signed(result,labels)
    assert (observed['exact'],observed['lost'],observed['reversed'],observed['extra'])==(481,10,1,20)
    return result
def actions(rows,visible,truth,overlap):
    assert len(rows)==len(truth)==552
    old=old_signed(visible,truth)
    iv={}
    failed=[]
    risk=Counter()
    for i,(r,y,prior) in enumerate(zip(rows,truth,old)):
        assert r.get('permission') is None
        new_ok=sorted(r['direct'])==y
        old_ok=sorted(prior['direct'])==y
        if new_ok!=old_ok:risk['better' if new_ok else 'worse']+=1
        if not new_ok:
            failed.append(dict(input=i,gold=y,got=r['direct'],public_text=visible[i][-1],review=r.get('review')))
        if 'upper' in r:
            lo,hi=set(r['lower']),set(r['upper'])
            risk['reviewed']+=int(r['review'])
            risk['uncertain_wrong']+=int(r['review']and not new_ok)
            risk['wrong_without_review']+=int(not r['review'] and not new_ok)
            risk['simultaneous_coverage']+=int(not r['empty'] and lo<=set(y)<=hi)
            risk['absent_from_upper']+=sum('!'in x for x in set(y)-hi)
            risk['unearned_possible_bans']+=sum('!'in x for x in hi-set(y))
    groups0={'all':range(552),'archive':range(432),'mercurial':range(432,492),'trac':range(492,552),
                'unmatched':[i for i in range(552) if i not in overlap]}
    if all('review'in r for r in rows):groups0['without_review']=[i for i,r in enumerate(rows) if not r['review']]
    for name,p in groups0.items():
        iv[name]={k:signed([source[i]for i in p],[truth[i]for i in p]) for k,source in (('new',rows),('old',old))}
    return dict(scores=iv,diagnostics=dict(risk),errors=failed)

def scope(pred,truth,names):
    assert len(pred)==len(truth)==768
    decisions={}
    bad=[]
    for j,title in enumerate(names):
        c=Counter(exact=0,ambiguous=0,correct=0,false=0)
        s=Counter(correct=0,false=0)
        for i in range(j*80,j*80+80):
            y=truth[i]
            p=SCOPE[pred[i]]
            c['ambiguous' if y=='clarify' else 'exact']+=int(y==p)
            wrong=[]
            for n,targets in enumerate(WINDOWS):
                gold=accepted(CODE[SCOPE.index(y)],targets)
                proposal=accepted(CODE[pred[i]],targets)
                if proposal is not None:
                    d=c if n<7 else s
                    d['correct'if gold==proposal else 'false']+=1
                    if gold!=proposal:wrong.append(n)
            if wrong:bad.append(dict(i=i,truth=y,decision=p,windows=wrong))
        good=c['exact']>=54 and c['ambiguous']==20 and c['correct']>=108 and c['false']==0 and s['correct']>=162 and s['false']==0
        decisions[title]=dict(base=dict(c),stress=dict(s),passed=good)
    total={k:sum(r['base'][k] for r in decisions.values())for k in ('exact','ambiguous','correct','false')}
    total.update(stress_correct=sum(r['stress']['correct']for r in decisions.values()),stress_false=sum(r['stress']['false']for r in decisions.values()),
        cohorts=sum(r['passed']for r in decisions.values()),prompts_with_false=len(bad),
        paired_clear=sum(SCOPE[pred[i]]==truth[i]for i in range(720,744)),paired_unclear=pred[744:].count(0))
    return dict(summary=total,details=decisions,unsafe=bad)
def receipts(rows,visible,truth,overlap):
    base=load(I/'conditional/paired-output.json')['paired']
    rules={k:[r[k]for r in rows] for k in ('direct','selective') if all(k in r for r in rows)}
    rules['prior']=[SCOPE.index(r['decision'])for r in base]
    shapes=list(groups())
    comparison={k:scope(pred,truth,shapes)for k,pred in rules.items()}
    assert comparison['prior']['summary']['prompts_with_false']==8
    for report in comparison.values():
        for r in report['unsafe']:r['text']=visible[r['i']]
    return dict(scores=comparison,overlap=overlap)
def audit(tag):
    lock=ROOT/('forecast-'+tag+'.json')
    meta=load(lock)
    assert all(sha(ROOT/k)==h for k,h in meta['code'].items())
    label=meta['kind']
    path=CACHE/('predictions-'+tag+'.json')
    assert sha(path)==meta['predictions']
    raw=CACHE/('public-'+label+'.json')
    assert sha(raw)==meta['input']
    inputs,grades=panels()
    assert load(raw)==inputs[label]
    overlap=meta['metadata'].get('overlap',[])
    report=(actions if label=='acts' else receipts)(load(path),inputs[label],grades[label],overlap)
    if label=='acts':print(tag,report['scores']['all'],report['diagnostics'],flush=True)
    else:print(tag,{k:v['summary'] for k,v in report['scores'].items()},flush=True)
    put(ROOT/('scores-'+tag+'.json'),dict(data=report,lock=sha(lock),retrospective=True,chapter_pass=False))
if __name__=='__main__':
    assert __debug__
    for name in sys.argv[1:]:audit(name)
