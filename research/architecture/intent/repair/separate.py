"""Learn whether the speaker assigns anything. Keep unresolved vetoes live across readers."""
from evaluate_repair import *
from data import cache
from relations import F
from sklearn.svm import LinearSVC
import numpy as np

def roles(vec):
    return torch.stack([torch.cat([F.normalize(f(v[:,1].float(),dim=0),dim=0) for f in (torch.mean,torch.amax,torch.amin)]) for v in vec]).numpy()

def fit():
    base,vec=cache()
    add,more,ids,sha=torch.load(ROOT/'vectors.tmp',map_location='cpu',weights_only=True)
    assert sha==digest(ROOT/'data.py')
    x=roles([vec[i] for i in ids]+more)
    y=np.array([bool(z[3]) for z in [base[i] for i in ids]+add])
    def fit_one(labels):
        clf=LinearSVC(C=2,class_weight='balanced',random_state=127).fit(x,labels)
        return torch.tensor(np.r_[clf.coef_.ravel(),clf.intercept_])
    torch.save((fit_one(y),fit_one(np.random.default_rng(42).permutation(y))),ROOT/'roles.pt')

@torch.inference_mode()
def propose(ex,vec,library,paths,roleweights):
    text,item,owner,_=tensorize(ex,vec,1)
    names,lib=library
    nearest=(text.float()@lib[:,1].T).argmax(-1)
    lp=[]
    for path in paths:
        m=Binder()
        m.load_state_dict(torch.load(path,weights_only=True,map_location='cpu'))
        lp.append(m.eval()(text[owner],item))
    lp=torch.stack(lp)
    # The previous reader preserves more vetoes. Keep a second channel for every disagreement.
    original=lp[0]
    recent=lp[1:].mean(0)
    scores=.55*original+.45*recent
    role=np.c_[roles(vec),np.ones(len(vec))]@roleweights.numpy()
    output=[]
    j=0
    for i,(items,_,_,_) in enumerate(ex):
        signatures=[set() for _ in paths]
        votes=set()
        for entity in range(len(items)):
            for a in range(len(vec[i])):
                task=names[int(nearest[i,a])]
                def edge(k):return str(entity)+('!' if k==2 else '')+task
                for sig,k in zip(signatures,lp[:,j,a].argmax(1).tolist()):
                    if k:sig.add(edge(k))
                sign=int(scores[j,a].argmax())
                if sign:votes.add(edge(sign))
            j+=1
        union=set.union(*signatures)
        uncertain={t for t in union if '!' in t}
        active=votes if role[i]>0 else set()
        output.append(dict(role=round(float(role[i]),4),proposed=sorted(active),raw=sorted(votes),
                           preserved=sorted(active|uncertain),review=bool(uncertain-active or not active and role[i]>0),
                           permission=None))
    return output

def evaluate(final=False):
    data=challenge() if final else regressions()
    ex,vec,lib=torch.load(ROOT/('challenge-vectors.tmp' if final else 'regression-vectors.tmp'),weights_only=True)
    assert ex==inputs(data)
    paths=[R/'binder1.pt',ROOT/'model-4407.pt']
    if (ROOT/'model-6281.pt').exists():paths.append(ROOT/'model-6281.pt')
    if final:assert len(paths)==3
    normal,shuffled=torch.load(ROOT/'roles.pt',weights_only=True)
    records=propose(ex,vec,lib,paths,normal)
    result={'records':records}
    for key in ['raw','proposed','preserved','shuffled']:
        if key=='shuffled':
            noise=np.c_[roles(vec),np.ones(len(vec))]@shuffled.numpy()
            pred=[r['raw'] if n>0 else [] for r,n in zip(records,noise)]
        else:pred=[r[key] for r in records]
        result[key]={}
        for name,sl in ([('challenge',slice(None))] if final else [('old',slice(156)),('diagnostic',slice(156,None))]):
            result[key][name]=stats(data[sl],pred[sl])
            print(key,name,result[key][name]['counts'])
    (ROOT/('separate-challenge.json' if final else 'separate.json')).write_text(json.dumps(result,indent=2)+'\n')

if __name__=='__main__':
    if '--fit' in sys.argv:fit()
    evaluate('--challenge' in sys.argv)
