"""Offline inspection only. No operational authority or automatic model selection."""
import argparse,json
from evaluate import load,predict,WIDTHS,np

def propose(net,project_items,selected,utterance,previous):
    if not project_items or len(set(k.casefold() for k in project_items))!=len(project_items):
        raise ValueError('unique manifest names required')
    if not 0<=selected<len(project_items):raise ValueError('select a known project item')
    if len(previous)!=len(project_items) or any(len(r)!=5 or any(type(v)!=int or not 0<=v<w
          for v,w in zip(r,WIDTHS)) for r in previous):raise ValueError('invalid prior state')
    sample=(project_items,selected,utterance,previous,previous)
    ids,distribution,features=predict(net,[sample])
    return ids[0],distribution,features

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('text')
    parser.add_argument('--items',nargs='+',default=['Harbor','Juniper'])
    parser.add_argument('--selected',type=int,default=0)
    parser.add_argument('--previous',help='JSON matrix in the same project item order')
    parser.add_argument('--model',type=int,choices=[12500,1250,2],default=12500)
    args=parser.parse_args()
    prior=json.loads(args.previous) if args.previous else [[0]*5 for item in args.items]
    ids,p,h=propose(load(args.model),args.items,args.selected,args.text,prior)
    print(json.dumps(dict(items=args.items,proposal=ids.tolist(),features=list(h.shape),
          probabilities=p.round(4).tolist(),permission=None,enabled=False),indent=2))
