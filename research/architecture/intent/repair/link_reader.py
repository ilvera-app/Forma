"""One event has an action, target, sign and source. No case labels are needed."""
from link_model import Reader
from round2_bind import arrays,apply,torch,ROOT
from collections import Counter

def materialize(events,fallback,mode='learned'):
    if not any(e['kind']=='reference' for e in events):
        return dict(edges=fallback,unresolved=[],links=[],permission=None)
    prior=[]
    edges=set()
    links=[]
    unresolved=[]
    for event in events:
        if event['kind']=='direct':
            prior.append(event)
            action=event['action']
        else:
            candidates=[p for p in prior if p['token']<event['token']]
            address=event['address']
            target=None
            if candidates and mode=='nearest':target=candidates[-1]
            elif mode=='learned':
                if len(candidates)==1 and address==0:target=candidates[0]
                elif len(candidates)>=2 and address in (1,2):target=candidates[0 if address==1 else -1]
            if target is None:
                unresolved.append(dict(token=event['token'],entity=event['entity'],sign=event['sign'],
                                       alternatives=[p['token'] for p in candidates]))
                continue
            action=target['action']
            links.append(dict(token=event['token'],source=target['token'],action=action,
                              entity=event['entity'],sign=event['sign']))
        edges.add(str(event['entity'])+('!' if event['sign']==2 else '')+action)
    return dict(edges=sorted(edges),unresolved=unresolved,links=links,permission=None)

@torch.inference_mode()
def events(ex,vec):
    bank=torch.load(ROOT/'support2.pt',weights_only=True,map_location='cpu')
    fallback=apply(ex,vec,bank)
    m=Reader()
    m.load_state_dict(torch.load(ROOT/'link-reader.pt',weights_only=True,map_location='cpu'))
    m.eval()
    text,features,owner,y,align=arrays(ex,vec,bank)
    logits,q=m(text[owner],features)
    labels=logits.argmax(-1)
    pointers=q.argmax(-1)
    records=[[] for _ in ex]
    counter=Counter()
    for b,i in enumerate(owner.tolist()):
        entity=counter[i]
        counter[i]+=1
        for k,code in enumerate(labels[b,:len(vec[i])].tolist()):
            if code:
                rec=dict(token=k,entity=entity,sign=1+(code-1)%2)
                if code<3:rec.update(kind='direct',action=bank[0][int(align[i][1][k])])
                else:rec.update(kind='reference',address=int(pointers[b,k]))
                records[i].append(rec)
    return [dict(events=sorted(a,key=lambda x:(x['token'],x['entity'])),fallback=b) for a,b in zip(records,fallback)]

def deliver(record,mode):
    if mode=='baseline':return materialize([],record['fallback'])
    return materialize(record['events'],record['fallback'],mode)
