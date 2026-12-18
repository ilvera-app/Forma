"""Second trial. Preserve a whole-turn action when the span reader lacks an anchor."""
from dialogue import *

def prior_events(previous):
    if previous['events']:return previous['events']
    # The earlier reader can bind an operation without identifying a trustworthy word.
    # Multiple unlocated operations have no reliable order. Expose them as unresolved.
    edges=previous['fallback']
    if len(edges)!=1:return []
    edge=edges[0]
    return [dict(kind='direct',action=edge[1:].lstrip('!'),sign=2 if edge[1]=='!' else 1,
                 entity=int(edge[0]),token=-1,origin='whole previous turn')]

def resume(previous,current,offset):
    direct=prior_events(previous)
    new=[dict(e,token=e['token']+offset) for e in current['events']]
    out=materialize(direct+new,sorted(set(previous['fallback'])|set(current['fallback'])))
    out['edges']=sorted(set(out['edges'])|set(deliver(previous,'learned')['edges']))
    for link in out['links']:
        if link['source']==-1:link.update(source=None,origin='whole previous turn')
        else:link['origin']='previous span' if link['source']<offset else 'current span'
    return out

def run():
    data=[s.split('|') for s in (ROOT/'dialogue.txt').read_text().splitlines()]
    db=Checkpoints(ROOT/'dialogue.sqlite')
    metadata=json.loads((M/'handoff.json').read_text())
    context=dict(project=metadata['project'],revision=metadata['snapshot'],items=NAMES)
    saved=[restore(db.get(db.head(),'link/'+str(i)),dict(context,session=i)) for i in range(len(data))]
    db.close()
    assert all(saved)
    ex=[(NAMES,int(j),b,None) for j,a,b,*_ in data]
    enc=Encoder()
    now=events(ex,enc.embed([words(s) for _,_,s,_ in ex]))
    predictions=[]
    for earlier,later in zip(saved,now):
        predictions.append(resume(earlier['record'],later,len(words(earlier['sample'][2]))))
    output=ROOT/'handoff-predictions.json'
    output.write_text(json.dumps(predictions,indent=2))
    c=Counter()
    for i,((_,a,b,gold,source),row) in enumerate(zip(data,json.loads(output.read_text()),strict=True)):
        target=gold.split()
        valid=set(row['edges'])==set(target) and bool(row['unresolved'])==(source=='?')
        if source.isdigit():
            ref=int(source)
            src=prior_events(saved[i]['record'])
            valid=valid and ref<len(src) and any(
                l['origin'] in ('previous span','whole previous turn')
                and l['action']==target[ref][1:] and l['entity']==int(target[-1][0])
                and l['sign']==(2 if '!' in target[-1] else 1)
                and l['source']==(None if src[ref]['token']==-1 else src[ref]['token'])
                and src[ref]['entity']==int(target[ref][0]) for l in row['links'])
        else:valid=valid and not row['links']
        c[{'?':'unclear','-':'direct'}.get(source,'clear')]+=int(valid)
        c['lost']+=sum('!' in z for z in set(target)-set(row['edges']))
        if not valid:print('miss',i,row)
    print(c,flush=True)
    (ROOT/'handoff-results.json').write_text(json.dumps(c,indent=2)+'\n')

if __name__=='__main__':run()
