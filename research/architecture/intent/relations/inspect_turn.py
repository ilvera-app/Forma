"""Display proposed relations without publishing an action."""
import argparse,json
from relations import Encoder,support,read,words

def propose(items,selected,text):
    if not items or not 0<=selected<len(items):raise ValueError('select an item')
    if len(set(s.casefold() for s in items))!=len(items) or any(len(words(s))!=1 for s in items):
        raise ValueError('provide distinct single-token identifiers')
    tokens=words(text)
    if not tokens:raise ValueError('empty request')
    enc=Encoder()
    bank=support(enc)
    vecs=enc.embed([tokens])
    out=read([(items,selected,text,None)],vecs,bank,1)[0]
    return dict(proposals=[dict(item=items[j],action=action,stance=['absent','request','avoid'][v],
                word=tokens[k],index=k,similarity=round(sim,3),binding_score=round(prob,3))
                for j,action,v,k,sim,prob in out],permission=None,active=False)
if __name__=='__main__':
    args=argparse.ArgumentParser()
    args.add_argument('text')
    args.add_argument('--items',nargs='+',default=['Willow','Copper'])
    args.add_argument('--selected',type=int,default=0)
    a=args.parse_args()
    print(json.dumps(propose(a.items,a.selected,a.text),indent=2))
