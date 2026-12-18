"""Input manipulations only. Preserve all original predictions and failures."""
from evaluate_repair import *
import re

def run():
    data=regressions()+challenge()
    replacements='Juniper Orbit Moss'.split()
    renamed=[]
    for names,j,text,gold in data:
        for i,name in enumerate(names):
            text=re.sub(r'\b'+re.escape(name)+r'\b',replacements[i],text,flags=re.I)
        renamed.append((replacements[:len(names)],j,text,gold))
    ex=inputs(data)
    paths=[ROOT/f'model-{k}.pt' for k in (4407,6281)]
    encoder=Encoder()
    vectors=encoder.embed([words(s) for _,_,s,_ in ex])
    changed=encoder.embed([words(s) for _,_,s,_ in renamed])
    lib=bank(encoder)
    direct=predict(ex,vectors,lib,paths)
    other=predict(inputs(renamed),changed,lib,paths)
    swapped=[(names[::-1],len(names)-j-1,text,None) for names,j,text,_ in ex]
    result=predict(swapped,vectors,lib,paths)
    restored=[sorted(str(len(names)-1-int(e[0]))+e[1:] for e in pred) for (names,*_),pred in zip(ex,result)]
    free=[(names,(j+1)%len(names),text,None) for names,j,text,_ in ex]
    alt=predict(free,vectors,lib,paths)
    permutation=list(range(len(data)))
    random.Random(788).shuffle(permutation)
    permuted=predict([ex[i] for i in permutation],[vectors[i] for i in permutation],lib,paths)
    assert [direct[i] for i in permutation]==permuted
    report={}
    for name,sl in [('old',slice(156)),('diagnostic',slice(156,172)),('challenge',slice(172,None))]:
        report[name]=dict(reference=stats(data[sl],direct[sl])['counts'],renamed=stats(renamed[sl],other[sl])['counts'],
            changed=sum(x!=y for x,y in zip(direct[sl],other[sl])),
            manifest_order_changes=sum(x!=y for x,y in zip(direct[sl],restored[sl])),
            selection_changed=sum(x!=y for x,y in zip(direct[sl],alt[sl])),
            rename_examples=[[row[2],x,y] for row,x,y in zip(data[sl],direct[sl],other[sl]) if x!=y])
        print(name,{k:v for k,v in report[name].items() if k!='rename_examples'})
    (ROOT/'invariance.json').write_text(json.dumps(report,indent=2)+'\n')

if __name__=='__main__':run()
