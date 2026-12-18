"""Prevent reinterpreting a previous task when a reference arrives."""
from handoff_links import *
from link_trial import cases,score,inputs

def retained(previous,current,offset):
    base=deliver(previous,'learned')
    earlier=set(base['edges'])
    spans=[]
    for e in previous['events']:
        if e['kind']!='direct':continue
        edge=str(e['entity'])+('!' if e['sign']==2 else '')+e['action']
        if edge in earlier:spans.append(e)
    represented={str(e['entity'])+('!' if e['sign']==2 else '')+e['action'] for e in spans}
    if base['unresolved'] or represented!=earlier:
        spans=[]
        if len(earlier)==1 and not base['unresolved']:
            spans=prior_events(dict(events=[],fallback=list(earlier)))
    new=[dict(e,token=e['token']+offset) for e in current['events']]
    out=materialize(spans+new,sorted(earlier|set(current['fallback'])))
    out['edges']=sorted(set(out['edges'])|earlier)
    for link in out['links']:
        if link['source']==-1:link.update(source=None,origin='whole previous turn')
        else:link['origin']='previous span' if link['source']<offset else 'current span'
    out['unresolved']=base['unresolved']+out['unresolved']
    out['conflicts']=[x for x in out['edges'] if '!' in x and x.replace('!','') in out['edges']]
    assert earlier<=set(out['edges']) and out['permission'] is None
    return out

def study():
    # Compare against the original harness without changing the saved reports.
    data,groups=cases()
    ex=inputs(data[252:])
    enc=Encoder()
    normalized_records=normalized(ex,enc)
    report=score(data[252:],groups[252:],normalized_records)
    print('normalized',[(name,s['exact'],s['lost']) for name,s in report['learned'].items()])
    for x in ex:
        for vocabulary in BANKS:
            names,j,text,_=x
            new=['Summit','Cobalt','Fern']
            for a,b in zip(names,new):text=text.replace(a,b)
            left=aliases(x,vocabulary)
            right=aliases((new,j,text,None),vocabulary)
            assert left[2]==right[2]
            # Names never mentioned have no feature except their focus bit.
            assert all(a==b or (a.casefold() not in words(left[2]) and b.casefold() not in words(right[2])) for a,b in zip(left[0],right[0]))
    samples=[line.split('|') for line in (ROOT/'dialogue.txt').read_text().splitlines()]
    db=Checkpoints(ROOT/'dialogue.sqlite')
    metadata=json.loads((M/'handoff.json').read_text())
    context=dict(project=metadata['project'],revision=metadata['snapshot'],items=NAMES)
    saved=[restore(db.get(db.head(),'link/'+str(i)),dict(context,session=i)) for i in range(len(samples))]
    db.close()
    turns=[(NAMES,int(j),b,None) for j,a,b,*_ in samples]
    now=events(turns,enc.embed([words(s) for _,_,s,_ in turns]))
    frozen=json.loads((ROOT/'handoff-predictions.json').read_text())
    replay=[retained(p['record'],n,len(words(p['sample'][2]))) for p,n in zip(saved,now)]
    comparison=[i for i,(r,z) in enumerate(zip(replay,frozen)) if any(r[k]!=z[k] for k in ('edges','links','unresolved'))]
    print('changes from previous replay',comparison)
    report['changes']=comparison
    report['replay']=replay
    (ROOT/'stable_results.json').write_text(json.dumps(report,indent=2)+'\n')

if __name__=='__main__':study()
