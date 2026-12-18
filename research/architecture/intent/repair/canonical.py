"""Remove arbitrary spelling only for supplied, unambiguous single-token identities."""
from evaluate_repair import *
import re

def canonical(example):
    names,j,text,_=example
    # Manifest slot numbers and surface spellings cannot influence the representation.
    forms={s.casefold():i for i,s in enumerate(names)}
    if len(forms)!=len(names) or not all(words(x)==[x.casefold()] for x in names):
        raise ValueError('ambiguous identifiers')
    tokenized=words(text)
    slots={}
    for token in tokenized:
        if token in forms and token not in slots:slots[token]=len(slots)
    aliases=['Atlas','Beacon','Cedar','Grove','Lotus','Acorn','Mist','Dune']
    available=[n for n in aliases if n.casefold() not in set(tokenized)-set(forms)]
    if len(names)>len(available):raise ValueError('unresolved identifier collision')
    for s in names:slots.setdefault(s.casefold(),len(slots))
    names2=[available[slots[n.casefold()]] for n in names]
    return (names2,j,' '.join(names2[forms[t]] if t in forms else t for t in tokenized),None)

def run():
    data=regressions()+challenge()
    normalized=list(map(canonical,inputs(data)))
    changed=[]
    for names,j,text,_ in inputs(data):
        new='Juniper Orbit Moss'.split()[:len(names)]
        for a,b in zip(names,new):text=re.sub(r'\b'+re.escape(a)+r'\b',b,text,flags=re.I)
        changed.append(canonical((new,j,text,None)))
    assert normalized==changed
    enc=Encoder()
    vec=enc.embed([words(s) for _,_,s,_ in normalized])
    library=bank(enc)
    paths=[ROOT/f'model-{k}.pt' for k in (4407,6281)]
    pred=predict(normalized,vec,library,paths)
    result={}
    for name,sl in [('old',slice(156)),('diagnostic',slice(156,172)),('challenge',slice(172,None))]:
        result[name]=stats(data[sl],pred[sl])
        print(name,result[name]['counts'])
    result['rename_checks']=len(normalized)
    (ROOT/'canonical.json').write_text(json.dumps(result,indent=2)+'\n')

if __name__=='__main__':run()
