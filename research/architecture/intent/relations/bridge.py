"""Post-trial bridge. Transfer the unchanged public-data boundary model to the software tasks."""
from mask import *
from parts import Boundaries,extract

def run():
    enc=Encoder()
    segmenter=Boundaries()
    segmenter.load_state_dict(torch.load(D/'boundaries.pt',weights_only=True))
    segmenter.eval()
    totals=Counter()
    records=[]
    for ex,gold,group,file,n in [(*examples(),'trial.txt',1),(*cases('transfer.txt'),'transfer.txt',2),(*cases('mask.txt'),'mask.txt',0)]:
        bank=bank_for(enc,n)
        if n==0:
            names,lib=bank
            for line in (D/'cards.txt').read_text().splitlines():
                task,*phrases=line.split('|')
                cards=[unmark(w.replace('@',s)) for s in phrases for w in ('@','please @ for Atlas','on Beacon @','do not @')]
                vec=enc.embed([t for t,_ in cards])
                lib=torch.cat([lib,torch.stack([v[k[0]] for (_,k),v in zip(cards,vec)]).float()])
                names.extend([task]*len(cards))
            bank=names,lib
        original=read(ex,enc.embed([words(s) for _,_,s,_ in ex]),bank,1)
        prior=json.loads((D/'mask-edges.json').read_text())
        previous=prior['fresh']['original'] if n==0 else json.loads((D/'transfer-edges.json').read_text())['fresh' if n==2 else 'regression']['original']
        def as_set(r):return {key(*e) for e in r}
        assert list(map(as_set,original))==list(map(as_set,previous))
        parts=extract(enc,segmenter,[t.split() for _,_,t,_ in ex])
        flat=[(items,focus,turn,None) for (items,focus,_,_),spans in zip(ex,parts) for turn in spans]
        pred=iter(read(flat,enc.embed([words(s) for _,_,s,_ in flat]),bank,1))
        local=Counter()
        for i,(before,split,expected) in enumerate(zip(original,parts,gold)):
            combined=set()
            for s in split:combined.update(as_set(next(pred)))
            first=as_set(before)
            local.update(total=1,exact_before=int(first==expected),exact_after=int(combined==expected),
                         repaired=int(first!=expected and combined==expected),regressed=int(first==expected and combined!=expected),
                         multi=int(len(expected)>1),multi_before=int(len(expected)>1 and first==expected),
                         multi_after=int(len(expected)>1 and combined==expected),split=int(len(split)>1),
                         reversed_before=sum(k.endswith('!edit') and k.replace('!','') in first for k in expected),
                         reversed_after=sum(k.endswith('!edit') and k.replace('!','') in combined for k in expected))
            records.append(dict(file=file,index=i,pieces=split,before=sorted(first),after=sorted(combined),gold=sorted(expected)))
        totals.update(local)
        print(file,dict(local),flush=True)
    print('all',dict(totals))
    (D/'bridge.json').write_bytes(encode(dict(totals=totals,examples=records)))
if __name__=='__main__':run()
