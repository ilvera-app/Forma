"""Input-only predictors. Grade after prediction. Same action library across the entire batch."""
from data import ROOT,R,words,Encoder,torch,json,regressions,digest,unmark
from relations import Binder,tensorize,support
from collections import Counter
import random,sys

def challenge():
    return [(['Sable','Kite','Amber'],int(focus),text,gold.split()) for focus,gold,text in
            (line.split('|') for line in (ROOT/'challenge.txt').read_text().splitlines())]

def inputs(data):
    return [(names,j,text,None) for names,j,text,_ in data]

def bank(enc):
    names,lib=support(enc)
    for f in ['extra.txt','cards.txt']:
        pairs=[(task,s) for line in (R/f).read_text().splitlines() for task,*phrases in [line.split('|')] for s in phrases]
        cards=[(task,unmark(w.replace('@',s))) for task,s in pairs for w in ('@','please @ for Atlas','on Beacon @','do not @')]
        vec=enc.embed([t for _,(t,_) in cards])
        lib=torch.cat([lib,torch.stack([v[k[0]] for (_,(_,k)),v in zip(cards,vec)]).float()])
        names.extend([t for t,_ in cards])
    return names,lib

@torch.inference_mode()
def predict(ex,vec,library,paths):
    text,item,owner,_=tensorize(ex,vec,1)
    names,lib=library
    nearest=(text.float()@lib[:,1].T).argmax(-1)
    logits=[]
    for p in paths:
        m=Binder()
        m.load_state_dict(torch.load(p,weights_only=True,map_location='cpu'))
        logits.append(m.eval()(text[owner],item))
    pooled=torch.stack(logits).mean(0)
    out=[set() for _ in ex]
    indexes=Counter()
    for b,i in enumerate(owner.tolist()):
        entity=indexes[i]
        indexes[i]+=1
        for token,sign in enumerate(pooled[b,:len(vec[i])].argmax(1).tolist()):
            if sign:
                task=names[int(nearest[i,token])]
                out[i].add(str(entity)+('!' if sign==2 else '')+task)
    return [sorted(a) for a in out]

def stats(dataset,preds):
    c=Counter(n=len(dataset),exact=0,empty=0,background=0,lost=0,reversed=0,vetoes=0,extra=0)
    errors=[]
    for (_,_,s,gold),proposal in zip(dataset,preds,strict=True):
        truth=set(gold)
        got=set(proposal)
        c['exact']+=int(got==truth)
        if not truth:
            c['empty']+=int(not got)
            c['background']+=1
        c['extra']+=len(got-truth)
        c['vetoes']+=sum('!' in k for k in truth)
        c['lost']+=sum('!' in k for k in truth-got)
        c['reversed']+=sum('!' in k and k.replace('!','') in got for k in truth)
        if got!=truth:errors.append([s,gold,proposal])
    return dict(counts=dict(c),errors=errors,proposals=preds)

def run(final):
    data=challenge() if final else regressions()
    ex=inputs(data)
    saved=ROOT/('challenge-vectors.tmp' if final else 'regression-vectors.tmp')
    if saved.exists():
        orig,vec,lib=torch.load(saved,weights_only=True,map_location='cpu')
        assert ex==orig
    else:
        enc=Encoder()
        vec=enc.embed([words(s) for _,_,s,_ in ex])
        lib=bank(enc)
        torch.save((ex,vec,lib),saved)
    paths=[ROOT/f'model-{k}.pt' for k in (4407,6281)]
    variants={'prior':[R/'binder1.pt'],'first':paths[:1]}
    if paths[1].exists():variants.update(second=paths[1:],joint=paths)
    if final:assert 'joint' in variants
    result={}
    for name,p in variants.items():
        pred=predict(ex,vec,lib,p)
        if final:
            result[name]=stats(data,pred)
            print(name,result[name]['counts'])
        else:
            result[name]=dict(old=stats(data[:156],pred[:156]),diagnostic=stats(data[156:],pred[156:]))
            print(name,result[name]['old']['counts'],result[name]['diagnostic']['counts'])
    file=ROOT/('challenge-results.json' if final else 'regression.json')
    file.write_text(json.dumps(result,indent=2)+'\n')

if __name__=='__main__':run('--challenge' in sys.argv)
