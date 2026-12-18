"""Frozen comparisons. The grade is unavailable to the model functions."""
import sys,json,time,statistics,tempfile
from collections import Counter
from relations import *
from sklearn.svm import LinearSVC
from sklearn.linear_model import LogisticRegression
sys.path.insert(0,str(D.parents[1]/'memory'))
from checkpoint import Checkpoints
from store import encode,digest
from review import copy_store

def examples():
    prompts=[];answers=[];kind=[]
    for line in (D/'trial.txt').read_text().splitlines():
        group,focus,keys,turn=line.split('|')
        names=['Willow','Copper']+(['Flint'] if group=='three' else [])
        prompts.append((names,int(focus),turn,None))
        answers.append(set(keys.split()))
        kind.append(group)
    assert Counter(kind)==dict(known=40,new=16,three=12,none=8,focus=8)
    return prompts,answers,kind

def key(i,task,p,*_):return str(i)+('!' if p==2 else '')+task

def pooled(train,trainvec,examples,features):
    # A model with target-conditioned pooling but no action span supervision.
    def rows(samples,vecs):
        matrix=[]; gold=[]
        for (names,f,text,tags),v in zip(samples,vecs):
            ws=unmark(text)[0] if tags is not None else words(text)
            x=v[:,1].float().numpy()
            for j,name in enumerate(names):
                loc=[i for i,w in enumerate(ws) if w==name.casefold()]
                weights=np.exp(-np.abs(np.arange(len(ws))[:,None]-np.array(loc)).min(1)/3) if loc else np.ones(len(ws))
                matrix.append(np.r_[x.mean(0),np.average(x,0,weights=weights),float(j==f),float(bool(loc))])
                gold.append({task:pol for task,pol,targets in (tags or []) if j in targets})
        return np.array(matrix),gold
    x,gold=rows(train,trainvec)
    test,_=rows(examples,features)
    outputs=[[] for _ in examples]
    for task in ACTIONS:
        model=LinearSVC(C=1.,dual=False,max_iter=400,random_state=4407).fit(x,[g.get(task,0) for g in gold])
        ids=iter(model.predict(test))
        for i,(names,*_) in enumerate(examples):
            for j in range(len(names)):
                pol=int(next(ids))
                if pol:outputs[i].append([j,task,pol])
    return outputs

def old(questions):
    sys.path.insert(0,str(D.parent/'meaning'))
    from evaluate import load
    from model import predict
    net=load(2)
    result=[]
    samples=[(names,focus,turn,[[0]*5]*2,[[0]*5]*2) for names,focus,turn,_ in questions]
    for state in predict(net,samples)[0]:
        result.append([[i,task,int(v)] for i,row in enumerate(state) for task,v in zip(['receipt']+ACTIONS,row) if v])
    return result

def grades(results,answers,kind):
    scores={}
    for group in dict.fromkeys(kind[:len(results)]):
        stats=Counter()
        for edges,gold,t in zip(results,answers,kind):
            if t!=group:continue
            got={key(*edge) for edge in edges}
            stats.update(n=1,exact=int(gold==got),active=len(gold),proposed=len(got),tp=len(gold&got),
                multi=int(len(gold)>1),multi_exact=int(len(gold)>1 and got==gold))
            for g in gold:
                if g.endswith('!edit'):
                    stats['protected']+=1
                    stats['lost']+=int(g not in got)
                    stats['reversed']+=int(g.replace('!','') in got)
        scores[group]=dict(stats)
    return scores

def git_control(enc):
    # Reuse the earlier supervised language data and independent native grades.
    def lines(name):
        return [s.split('|',1) for s in (D.parent/'goals'/name).read_text().splitlines()]
    train=lines('training.txt');questions=lines('questions.txt')
    emb=enc.embed([words(s) for _,s in train+questions])
    x=F.normalize(torch.stack([v[:,1].float().mean(0) for v in emb])).numpy()
    model=LinearSVC(C=2,random_state=4407).fit(x[:len(train)],[l for l,_ in train])
    guess=model.predict(x[len(train):])
    from evaluate import receipt
    labels=['absent','personal','shared','timed','clarify']
    pred=np.array([[[labels.index(g)]] for g in guess])
    return receipt(pred,[(None,None,None,None,[[labels.index(l)]]) for l,_ in questions])

def main():
    assert __debug__
    for line in (D/'frozen.txt').read_text(encoding='utf-8-sig').splitlines():
        name,sha=line.split()
        assert digest((D/name).read_bytes())==sha.lower()
    prompts,answers,kind=examples()
    enc=Encoder()
    bank=support(enc)
    vecs=enc.embed([words(p[2]) for p in prompts])
    methods={}
    for label,which,ablate in [('relations',1,False),('random',0,False),('no_selection',1,True)]:
        methods[label]=read(prompts,vecs,bank,which,ablate)
    methods['previous']=old(prompts[:40])
    print('span and previous predictions ready',flush=True)
    examples0,v=cache()
    methods['pooled']=pooled(examples0,v,prompts,vecs)
    del examples0,v
    (D/'predictions.json').write_bytes(encode(methods))
    scores={k:grades(v,answers,kind) for k,v in methods.items()}
    for k,r in scores.items():print(k,{g:z['exact'] for g,z in r.items()},flush=True)
    native=git_control(enc)
    print('Git diagnostic',native,flush=True)
    timings=[]
    for p in prompts[:40]:
        t=time.perf_counter()
        v=enc.embed([words(p[2])])
        read([p],v,bank,1)
        timings.append((time.perf_counter()-t)*1000)
    weights=digest((D/'binder1.pt').read_bytes())
    # Keep identifiers, signed actions and evidence references in numerical form.
    actions=list(dict.fromkeys(bank[0]))
    links=[]
    for i,edges in enumerate(methods['relations']):
        for item,task,polarity,tok,*_ in edges:links.append((i,item,actions.index(task),polarity,tok))
    array=np.array(links,dtype='<i4')
    latent=torch.stack([vecs[i][token,1] for i,_,_,_,token in links]).numpy()
    raw=[a.tobytes() for a in [array,latent]]
    note=dict(rows=len(links),actions=actions,weights=weights,permission=None,active=False,
        provenance='authored local trial',refs=[digest(b) for b in raw],widths=[5,384])
    with tempfile.TemporaryDirectory() as tmp:
        path=Path(tmp)/'db'
        copy_store(D.parent/'meaning/comparison.sqlite',path)
        m=Checkpoints(path)
        root=m.head()
        h=m.commit(root,'candidate relations',{'intent/relations':note,'intent/relation-inputs':prompts},blobs=raw)
        m.close()
        m=Checkpoints(path)
        assert m.head()==h and m.get(h,'intent/relations')==note
        assert all(m.bytes(digest(b))==b for b in raw) and not m.get(h,'intent/release')['enabled']
        m.close()
        copy_store(path,D/'relations.sqlite')
    current=scores['relations']
    report=dict(scores=scores,native=native,previous=root,head=h,weights=weights,
       median_ms=statistics.median(timings),p95_ms=sorted(timings)[37],
       promising=(current['known']['exact']>=scores['previous']['known']['exact']+8
          and current['new']['exact']>=8 and not any(g.get('reversed') for g in current.values())))
    (D/'report.json').write_text(json.dumps(report,indent=2))
    print('Promising',report['promising'])
if __name__=='__main__':main()
