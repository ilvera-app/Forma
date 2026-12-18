"""Bounded cache of structural evidence only. Re-score on each new trace or checkpoint."""
from .role_space import Roles,vectors,np

class Session:
    def __init__(self):
        self.items={}
        self.src=None
    def score(self,model,src,base,options):
        if self.src!=src:
            self.items.clear()
            self.src=src
        bits,lines=base
        result=[]
        for e in options:
            k=(e["lo"],e["hi"],e["text"],e["op"])
            if k not in self.items:
                if len(self.items)>=512:self.items.pop(next(iter(self.items)))
                d=next(vectors(src,([],[]),[e]))
                self.items[k]=sorted((a,b)for a,b in d.items()if b)
            weight=lambda key:model.weights[model.vocab[key]]if key in model.vocab else 0.
            terms=list(self.items[k])
            family=e["op"].split("/")[0]
            for tag in ("pass","fail"):
                ids=[i for i,v in enumerate(bits)if bool(v)==(tag=="pass")and i<len(lines)]
                hit=sum(e["line"]in lines[i]for i in ids)/max(1,len(ids))
                terms.extend([("hit "+tag,hit),(tag+" "+family,hit)])
            result.append(sum(weight(a)*b for a,b in sorted(terms)))
        return np.array(result)
