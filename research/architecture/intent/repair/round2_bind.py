"""Only item manifest, focus and utterance enter the model."""
from bindings2 import *
from evaluate_repair import challenge,inputs,predict,stats

@torch.inference_mode()
def apply(ex,vec,bank,blind=False):
    m=Factor()
    m.load_state_dict(torch.load(ROOT/'factor.pt',weights_only=True,map_location='cpu'))
    m.eval()
    text,item,owner,_,matches=arrays(ex,vec,bank)
    if blind:item[:,:,9:]=0
    logits=m(text[owner],item)
    out=[set() for _ in ex]
    offset=Counter()
    for b,i in enumerate(owner.tolist()):
        entity=offset[i]
        offset[i]+=1
        for k,sign in enumerate(logits[b,:len(vec[i])].argmax(1).tolist()):
            if sign:
                task=bank[0][int(matches[i][1][k])]
                out[i].add(str(entity)+('!' if sign==2 else '')+task)
    return [sorted(a) for a in out]

def evaluate():
    fresh=[(['Fjord','Dawn','Plum'],int(j),s,g.split()) for j,g,s in
           (line.split('|',2) for line in (ROOT/'clauses2.txt').read_text().splitlines())]
    assert len(fresh)==40
    data=regressions()+challenge()+fresh
    from generate import training
    train={tuple(unmark(t)[0]) for _,_,t,_ in training()+list(paired())+list(controls())}
    overlap=[i for i,(_,_,s,_) in enumerate(data) if tuple(words(s)) in train]
    print('overlap',overlap)
    assert not [i for i in overlap if i>=212]
    ex=inputs(data)
    lib=torch.load(ROOT/'support2.pt',weights_only=True,map_location='cpu')
    enc=Encoder()
    vec=enc.embed([words(s) for _,_,s,_ in ex])
    primary=apply(ex,vec,lib)
    flipped=[(a,(j+1)%len(a),s,None) for a,j,s,_ in ex]
    reverse=apply(ex[::-1],vec[::-1],lib)[::-1]
    assert reverse==primary
    methods={'factor':primary,'previous':predict(ex,vec,lib,[ROOT/'model-4407.pt',ROOT/'model-6281.pt']),
             'no cues':apply(ex,vec,lib,True),'other selection':apply(flipped,vec,lib)}
    saved=ROOT/'bindings-out.json'
    saved.write_text(json.dumps(methods))
    out={}
    for mode,p in json.loads(saved.read_text()).items():
        for group,sl in [('prior',slice(156)),('reports',slice(156,172)),('first',slice(172,212)),('fresh',slice(212,None))]:
            result=stats(data[sl],p[sl])
            extra=sum(sum('!' in edge for edge in set(pred)-set(g)) for (*_,g),pred in zip(data[sl],p[sl]))
            result['counts']['extra vetoes']=extra
            out[mode+' '+group]=result
            print(mode,group,result['counts'])
    (ROOT/'round2-bind.json').write_text(json.dumps(dict(overlap=overlap,results=out),indent=2)+'\n')

if __name__=='__main__':evaluate()
