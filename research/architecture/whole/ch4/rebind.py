"""Rebuild native databases. No provider answers available to a reader or binding resolver."""
from panels import *
from collections import Counter
import tempfile,hashlib
from binding import bind,proposal,current
sys.path.insert(0,str(I/'review'))
def source(root,tag,seed):
    if tag=='tickets':
        from tickets import project,actual,CARD
        columns,views=project(root,seed)
        return CARD,None,columns,views,lambda:actual(root,views)
    if tag=='changesets':
        from native import observation,independent,BASE
        examples,columns,views=observation(root,seed)
        return BASE,examples,columns,views,lambda:{str(k):v for k,v in independent(root).items()}
    if tag=='wiki':
        from wiki import create,independent,CARD
        examples,columns,views,refs=create(root,seed)
        return CARD,examples,columns,views,lambda:independent(root,refs)
    if tag=='log':
        from django_log import observe,independent,CARD
        examples,columns,views=observe(root.with_suffix('.db'))
        return CARD,examples,columns,views,independent
    raise ValueError(tag)
def read_ids(tag):
    if tag=='settled':
        page=CACHE/'settlement-new_context.json'
        assert sha(page)==load(ROOT/'settlement-new_context.json')['pin']
        return load(page)['ids']
    p=CACHE/'open-intent.json'
    assert sha(p)==load(ROOT/'open-intent.json')['audit']
    return load(p)['choices'][tag]
def run(tag,version):
    assert tag in ('changesets','wiki','log','tickets')
    positive=read_ids(version)
    inputs=load(CACHE/'public-ask.json')
    offset={'changesets':480,'wiki':560,'log':640,'tickets':0}[tag]
    ids=range(offset,720 if tag=='tickets' else offset+80)
    seed=7762104
    with tempfile.TemporaryDirectory()as tmp:
        base,samples,mapping,windows,recheck=source(Path(tmp)/'trial',tag,seed)
        assert len(windows)==15 and len(mapping)==5
        rename=lambda k:hashbytes(('blind/'+k).encode())[:30]
        alternate=lambda row:{rename(k):v for k,v in reversed(list(row.items()))}
        if samples is not None:
            assert bind(samples)==mapping
            for col in mapping.values():
                assert not bind([(v,{k:x for k,x in row.items()if k!=col})for v,row in samples])
                assert not bind([(v,dict(row,twin=row[col])) for v,row in samples])
            second=bind([(v,alternate(row))for v,row in samples])
        else:
            # The ticket adapter independently verifies the mapping from probes itself.
            second={k:rename(v) for k,v in mapping.items()}
        stale=tamper=missing=0
        predictions=[]
        for i in ids:
            ctx=dict(project=tag,revision=version,request=inputs[i],user=base['person'])
            responses=[]
            code=CODE[positive[i]]
            for window in windows:
                d=proposal(ctx,code,base,mapping,window)
                assert d['permission'] is None
                assert not current(d,dict(ctx,revision='new'),code,base,mapping,window)
                assert not current(d,dict(ctx,user='different person'),code,base,mapping,window)
                assert not current(d,ctx,code,base,mapping,dict(window,dummy={}))
                assert not current(d,ctx,code,base,mapping,{})
                assert proposal(ctx,code,base,{},window)['candidate'] is None
                mix={key:alternate(row)for key,row in window.items()}
                assert proposal(ctx,code,base,second,mix)['candidate']==d['candidate']
                responses.append(d['candidate'])
                stale+=1;tamper+=3;missing+=1
            predictions.append(responses)
        # Seal proposed row identities before opening the other storage API.
        predpath=CACHE/f'rebind-{tag}-{version}.json'
        put(predpath,dict(ids=positive[offset:offset+len(ids)],source=sha(CACHE/'public-ask.json'),answers=predictions))
        actual=recheck()
        # Some providers return calibration writes as well as the eight test records.
        used={k for group in windows for k in group}
        assert len(used)==8 and used<=set(actual)
        actual={k:actual[k] for k in used}
        visible,truth=panels()
        assert visible['ask']==inputs
        stats=[Counter(correct=0,false=0,possible=0)for _ in range(2)]
        for idx,answers in zip(ids,load(predpath)['answers'],strict=True):
            target=truth['ask'][idx]
            stats[0]['ambiguous' if target=='clarify' else 'exact']+=int(SCOPE[positive[idx]]==target)
            for w,(answer,window) in enumerate(zip(answers,windows,strict=True)):
                ok=[]
                for name,row in window.items():
                    assert {k:row[field] for k,field in mapping.items()}==actual[name]
                    if target=='clarify':continue
                    fields=['file','reference','body']
                    if target!='shared':fields.append('person')
                    if target=='timed':fields.append('instant')
                    if all(actual[name][k]==base[k]for k in fields):ok.append(name)
                cnt=stats[int(w>=7)]
                cnt['possible']+=int(len(ok)==1)
                if answer is not None:cnt['correct'if ok==[answer] else 'false']+=1
        assert stats[0]['possible']==len(ids)*120//80 and stats[1]['possible']==len(ids)*180//80
        result=dict(project=tag,code=sha(ROOT/'rebind.py'),candidate=version,turns=len(ids),
             windows=stale,actual_records=len(actual),stale=stale,modified=tamper,missing_map=missing,
             seven=stats[0],stress=stats[1],forecast=sha(predpath),new_language=False,permission=None)
        put(ROOT/f'rebind-{tag}-{version}.json',result)
        print(tag,version,stats,flush=True)
if __name__=='__main__':
    assert __debug__
    run(*sys.argv[1:])
