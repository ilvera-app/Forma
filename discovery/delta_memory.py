"""Tie-aware protection and append-only consolidation for an opt-in coding session."""
from .consequence_space import Space,UTILITY,describe,np,read,sha,key,require,P,D,seal,Path
from .consequence_search import solve
from .delta_code import model,options,mutations,patch,ast

class Protected(Space):
    def protect(self,x,y):
        if len(x)<2:return
        z=self.rank(x)
        best=int(z.argmax())
        if not y[best,2]:return
        differences=x[best]-x[y[:,2]==0]
        if not len(differences):return
        # Identical feature vectors always tie in fixed catalogue order.
        # A tie must not discard all the other, enforceable comparisons.
        differences=differences[np.any(differences!=0,axis=1)]
        if not len(differences):return
        margins=differences@(self.w@UTILITY)
        require(np.min(margins)>=-1e-10,"invalid preference")
        self.constraints=np.vstack([self.constraints,differences])
        self.bound=np.r_[self.bound,np.minimum(np.maximum(margins*.5,0),.002)]
        self.count+=1

class CodingSession:
    """One writer, immutable per-round snapshots. Verifier is external and isolated."""
    def __init__(self,root):
        self.home=Path(root)
        self.index=0
        self.rules=model()
        path=P/"stable-4.npz"
        self.head=read(D/"stable.json")[-1]["sha"]
        require(sha(path)==self.head,"initial weights")
        for f in sorted(self.home.glob("*.commit.json")):
            item=read(f)
            require(f==self.name("commit.json")and item["parent"]==self.head,"journal")
            path=self.name("npz")
            require(sha(path)==item["weights"],"snapshot")
            self.head=key(item)
            self.index+=1
        self.net=Protected.restore(path)
    def name(self,ext):return self.home/f"{self.index:08d}.{ext}"
    def propose(self,source,bits,visits,verify,budget=40,expanded=True):
        """Pass bits in assertion order and one list of traced lines per assertion.
        verify receives source text and returns (pass bits, completed).
        No truth from a hidden evaluator is needed or accepted by the optimizer."""
        require(len(bits)>0 and all(t in (0,1)for t in bits)and len(visits)in (0,len(bits)),"invalid public observations")
        require(isinstance(budget,int)and budget>=0,"budget")
        actions=[]
        for e in mutations(source):
            try:ast.parse(patch(source,[e]))
            except (ValueError,SyntaxError):continue
            actions.append(e)
        if expanded:actions.extend(options(source,0,self.rules,actions))
        def probe(ids):
            result,complete=verify(patch(source,[actions[j]for j in ids]))
            require(type(complete)is bool and all(t in (0,1)for t in result)and len(result)<=len(bits),"observation")
            require(not complete or len(result)==len(bits),"incomplete suite")
            return result,complete
        result,batch=solve(self.net,source,(bits,visits),actions,probe,budget)
        result["edits"]=[actions[j]for j in result["choice"]]
        if batch is not None:
            import copy
            candidate=copy.deepcopy(self.net)
            x,y=batch
            candidate.observe(x,y)
            candidate.consolidate()
            candidate.protect(x,y)
            path=self.name("npz")
            h=candidate.store(path)
            record=dict(parent=self.head,source=key(source),weights=h,evidence=key([x.tolist(),y.tolist()]),result=result)
            self.head=seal(self.name("commit.json"),record)
            self.net=candidate
            self.index+=1
        return result
