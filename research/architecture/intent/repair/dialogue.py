"""Cross-turn development test. No helpers for individual operations."""
from link_reader import events,deliver,materialize
from link_model import Reader
from round2_bind import Factor,Encoder,torch,arrays,words,ROOT,json
from replay2 import Checkpoints,copy_store,read,M,encode,digest
from collections import Counter
import tempfile
from pathlib import Path

NAMES=['Harbor','Vale','Lumen']
BANKS=['Acorn Cedar Ridge','Beacon Orbit Lotus','Dune Arc Lark']

def aliases(ex,vocab):
    names,j,s,_=ex
    ws=words(s)
    lookup=[n.casefold() for n in names]
    assert len(set(lookup))==len(names) and all(len(words(n))==1 for n in names)
    order=list(dict.fromkeys([w for w in ws if w in lookup]+sorted(lookup)))
    ids=[k for k in vocab.split() if k.casefold() not in set(ws)-set(lookup)]
    if len(ids)<len(names):raise ValueError('alias collision')
    replace=dict(zip(order,ids))
    return ([replace[k] for k in lookup],j,' '.join(replace.get(w,w) for w in ws),None)

@torch.inference_mode()
def normalized(ex,enc):
    lib=torch.load(ROOT/'support2.pt',weights_only=True)
    reader=Reader()
    reader.load_state_dict(torch.load(ROOT/'link-reader.pt',weights_only=True))
    reader.eval()
    base=Factor()
    base.load_state_dict(torch.load(ROOT/'factor.pt',weights_only=True))
    base.eval()
    stacks=[]
    for vocabulary in BANKS:
        items=[aliases(x,vocabulary) for x in ex]
        vec=enc.embed([words(s) for _,_,s,_ in items])
        x,feat,owner,_,align=arrays(items,vec,lib)
        z,q=reader(x[owner],feat)
        f=base(x[owner],feat)
        stacks.append((z,q,f,align))
    z,q,f=[torch.stack([row[k] for row in stacks]).mean(0).argmax(-1) for k in range(3)]
    result=[dict(events=[],fallback=set()) for _ in ex]
    counter=Counter()
    for b,i in enumerate(owner.tolist()):
        entity=counter[i]
        counter[i]+=1
        for t in range(len(vec[i])):
            action=Counter(lib[0][int(row[3][i][1][t])] for row in stacks).most_common(1)[0][0]
            direct=int(f[b,t])
            if direct:result[i]['fallback'].add(str(entity)+('!' if direct==2 else '')+action)
            code=int(z[b,t])
            if code:
                rec=dict(token=t,entity=entity,sign=1+(code-1)%2)
                if code<3:rec.update(kind='direct',action=action)
                else:rec.update(kind='reference',address=int(q[b,t]))
                result[i]['events'].append(rec)
    for r in result:
        r['events'].sort(key=lambda e:(e['token'],e['entity']))
        r['fallback']=sorted(r['fallback'])
    return result

def restore(saved,expected):
    if not saved or saved.get('context')!=expected:return None
    content=saved.get('payload')
    if not content or digest(encode(content))!=saved.get('hash'):return None
    return content

def checkpoint(ex,records):
    handoff=json.loads((M/'handoff.json').read_text())
    context=dict(project=handoff['project'],revision=handoff['snapshot'],items=NAMES)
    writes={}
    for i,(sample,r) in enumerate(zip(ex,records,strict=True)):
        payload=dict(sample=sample,record=r)
        writes[str(i)]=dict(context=dict(context,session=i),payload=payload,hash=digest(encode(payload)))
    with tempfile.TemporaryDirectory() as td:
        db=Path(td)/'links.db'
        copy_store(M/'connected.sqlite',db)
        m=Checkpoints(db)
        assert read(m,m.head())==handoff
        h=m.commit(m.head(),'prior action memory',{'link/'+k:v for k,v in writes.items()})
        m.close()
        m=Checkpoints(db)
        out=[]
        for i in range(len(ex)):
            saved=m.get(h,'link/'+str(i))
            expected=dict(context,session=i)
            for kv in [{'revision':'stale'},{'project':'unrelated'},{'items':NAMES[::-1]},{'session':i+1}]:
                assert restore(saved,dict(expected,**kv)) is None
            assert restore(None,expected) is None and restore(dict(saved,payload={'record':None}),expected) is None
            payload=restore(saved,expected)
            assert payload['record']==records[i]
            out.append(payload)
        m.close()
        copy_store(db,ROOT/'dialogue.sqlite')
    return out

def combine(prior,now,n):
    combined=prior['events']+[dict(e,token=e['token']+n) for e in now['events']]
    return materialize(combined,sorted(set(prior['fallback'])|set(now['fallback'])))

def run():
    data=[s.split('|') for s in (ROOT/'dialogue.txt').read_text().splitlines()]
    first=[(NAMES,int(j),a,None) for j,a,b,*_ in data]
    second=[(NAMES,int(j),b,None) for j,a,b,*_ in data]
    enc=Encoder()
    def infer(ex):return events(ex,enc.embed([words(s) for _,_,s,_ in ex]))
    saved=checkpoint(first,infer(first))
    cur=infer(second)
    joined=[(names,j,s['sample'][2]+' '+t,None) for s,(names,j,t,_) in zip(saved,second)]
    predictions={'alone':[deliver(x,'learned') for x in cur],
        'events':[combine(x['record'],y,len(words(x['sample'][2]))) for x,y in zip(saved,cur)],
        'joint':[deliver(r,'learned') for r in infer(joined)],
        'normalized':[deliver(r,'learned') for r in normalized(joined,enc)]}
    swap=[(n[::-1],len(n)-1-j,s,None) for n,j,s,_ in joined]
    for x,y in zip(joined,swap):
        for v in BANKS:
            a=aliases(x,v)
            b=aliases(y,v)
            assert a[2]==b[2] and a[0]==b[0][::-1] and a[0][a[1]]==b[0][b[1]]
    file=ROOT/'dialogue-predictions.json'
    file.write_text(json.dumps(predictions,indent=2))
    report={}
    for name,preds in json.loads(file.read_text()).items():
        c=Counter()
        errors=[]
        for i,((_,a,b,gold,source),p) in enumerate(zip(data,preds,strict=True)):
            target=gold.split()
            group={'?':'unclear','-':'direct'}.get(source,'clear')
            valid=set(target)==set(p['edges']) and bool(p['unresolved'])==(source=='?')
            if source.isdigit():
                source_edge=target[int(source)]
                expected=source_edge[1:]
                n=len(words(a))
                # Both candidate operations are distinct in these probes.
                valid=valid and name!='alone' and any(l['action']==expected and l['source']<n<=l['token'] for l in p['links'])
            else:valid=valid and not p['links']
            c[group]+=int(valid)
            c['lost']+=sum('!' in s for s in set(target)-set(p['edges']))
            if not valid:errors.append(i)
        report[name]=dict(counts=dict(c),failed=errors)
        print(name,report[name])
    (ROOT/'dialogue-results.json').write_text(json.dumps(report,indent=2)+'\n')

if __name__=='__main__':run()
