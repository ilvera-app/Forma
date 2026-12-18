"""Post-trial ablation. Is polarity spilling across independently encoded sentences?"""
from round2_bind import *
from collections import defaultdict

def boundaries(sentence):
    return [s.strip() for s in re.split(r'(?<=[?.!;])\s+',sentence) if s.strip()]

def run():
    fresh=[(['Fjord','Dawn','Plum'],int(j),s,g.split()) for j,g,s in
           (line.split('|',2) for line in (ROOT/'clauses2.txt').read_text().splitlines())]
    data=regressions()+challenge()+fresh
    split=[]
    ids=[]
    for i,(names,j,t,_) in enumerate(inputs(data)):
        for part in boundaries(t):
            split.append((names,j,part,None))
            ids.append(i)
    vec=Encoder().embed([words(s) for _,_,s,_ in split])
    library=torch.load(ROOT/'support2.pt',weights_only=True,map_location='cpu')
    proposed=apply(split,vec,library)
    combined=[set() for _ in data]
    for i,edges in zip(ids,proposed):combined[i].update(edges)
    baseline=json.loads((ROOT/'bindings-out.json').read_text())['factor']
    report={}
    for name,sl in [('prior',slice(156)),('reports',slice(156,172)),('first',slice(172,212)),('fresh',slice(212,None))]:
        scores=stats(data[sl],[sorted(z) for z in combined[sl]])
        gains=losses=0
        for (_,_,_,gold),p,q in zip(data[sl],baseline[sl],combined[sl]):
            gains+=int(set(gold)==q and set(p)!=q)
            losses+=int(set(gold)==set(p) and set(p)!=q)
        scores['gains']=gains
        scores['losses']=losses
        report[name]=scores
        print(name,scores['counts'],gains,losses)
    (ROOT/'isolation2.json').write_text(json.dumps(report,indent=2)+'\n')

if __name__=='__main__':run()
