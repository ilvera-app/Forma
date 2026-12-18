"""The observer never sees grading IDs. Identity is a set of possible values per row."""
from collections import Counter
from match import feasible

def request_detail(counts,old,changed):
    return changed and counts[old]>1

class Tracker:
    def __init__(self,initial,seq=0):
        self.seq=seq
        self.counts=Counter(initial.values())
        self.state={i:{x} for i,x in initial.items()}

    def observe(self,seq,op,page,token):
        if self.state is None or seq!=self.seq+1:
            self.state=None
            return
        new=Counter(page)
        gone=list((self.counts-new).elements())
        added=list((new-self.counts).elements())
        self.seq,self.counts=seq,new
        if op=='update' and not gone and not added:
            return
        if op=='insert' and token is not None and token not in self.state and len(added)==1 and not gone:
            self.state[token]={added[0]}
        elif op=='delete' and token in self.state and len(gone)==1 and not added and gone[0] in self.state[token]:
            del self.state[token]
        elif op=='update' and len(gone)==len(added)==1:
            a,b=gone[0],added[0]
            possible=[k for k,v in self.state.items() if a in v]
            if token is not None and token not in possible:
                self.state=None
                return
            if token is not None:self.state[token]={b}
            else:
                for k in possible:self.state[k].add(b)
            if a not in new:
                for k in possible:self.state[k].discard(a)
        else:
            self.state=None
            return
        # Remove impossible candidates given multiplicities. Never choose a tie.
        if all(len(v)==1 for v in self.state.values()):
            if Counter(next(iter(v)) for v in self.state.values())!=new:self.state=None
            return
        keys=list(self.state)
        slots=list(new.elements())
        g=feasible([{i for i,v in enumerate(slots) if v in self.state[k]} for k in keys])
        self.state=None if g is None else {k:{slots[j] for j in js} for k,js in zip(keys,g)}
