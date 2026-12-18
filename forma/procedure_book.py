"""Opt-in library for relation tasks, learned solely from numeric pairs.
A fit is provisional. Verification on supplied review examples is required for storage.
"""
from pathlib import Path
from . import procedures as p,dimension_search as ds,gap_search as gap,procedure_memory as mem
from .paths import require,read,sha,key,seal


def _fits(code,n,pairs):
    return bool(code and pairs and ds.execute(code,n,[x for x,y in pairs])==[y for x,y in pairs])


class Book:
    """Immutable versions. The current head is provided explicitly when reopening."""
    def __init__(self,root,domain,head=None):
        require(domain,"Missing domain")
        self.root=Path(root)
        self.scope=key([domain,sha(__file__),sha(mem.WEIGHTS),sha(p.__file__),sha(ds.__file__),sha(gap.__file__)])
        self.head=head
        self.entries={}
        self.refuted={}
        if head:
            require(len(head)==64 and all(t in "0123456789abcdef" for t in head),"Invalid head")
            data=read(self.root/(head+".json"))
            require(key(data)==head and data["scope"]==self.scope,"Wrong scope or corrupt book")
            self.entries=data["entries"]
            self.refuted=data["refuted"]

    def _save(self,record):
        state=dict(scope=self.scope,parent=self.head,entries=self.entries,refuted=self.refuted,record=record)
        head=key(state)
        seal(self.root/(head+".json"),state)
        self.head=head
        return head

    def propose(self,pairs):
        """Anonymous seven-node demonstrations. Use evidence rather than a task name as the lookup key."""
        require(len(pairs)>0,"Missing examples")
        blocked=self.refuted.get(key(pairs),[])
        compatible=[row["program"]for row in self.entries.values() if key(row["program"]) not in blocked and _fits(row["program"],7,pairs)]
        if len(compatible)>1:
            return dict(status="ambiguous",matches=len(compatible),program=None)
        if compatible:return dict(status="recalled",program=compatible[0])
        result=ds.search(7,pairs)
        if key(result["program"]) in blocked:return dict(status="refuted",program=None)
        return dict(status="new" if result["program"] else "hold",program=result["program"],
                    candidates=result["tried"])

    def investigate(self,pairs,review):
        """Fresh eleven-node probes. Re-admit a challenged rule only after another independent check."""
        require(pairs and review,"Measurements required")
        proposal=self.propose(pairs)
        code=proposal["program"]
        refuted=bool(code and not _fits(code,11,review))
        if refuted:self.refuted.setdefault(key(pairs),[]).append(key(code))
        if code and not refuted:
            self.entries[key(code)]=dict(program=code,evidence=key([pairs,review]))
            status="reviewed"
        else:
            revised=gap.search(7,pairs,extra=review,limit=24000)
            code=revised["program"]
            status="needs fresh check" if code else "hold"
        receipt=dict(status=status,proposal=proposal,refuted=refuted,program=code,
                     demos=pairs,review=review)
        head=self._save(receipt)
        return dict(status=status,refuted=refuted,program=code,head=head)

    def confirm(self,n,checks):
        require(self.head and checks,"No pending knowledge or checks")
        latest=read(self.root/(self.head+".json"))
        require(key(latest)==self.head,"Changed branch")
        record=latest["record"]
        require(record["status"]=="needs fresh check","No pending revision")
        old={(7,x)for x,_ in record["demos"]}|{(11,x)for x,_ in record["review"]}
        require(all((n,x) not in old for x,_ in checks),"Reused a training example")
        code=record["program"]
        ok=_fits(code,n,checks)
        if ok:self.entries[key(code)]=dict(program=code,evidence=key([self.head,n,checks]))
        status="reviewed" if ok else "hold"
        return dict(status=status,head=self._save(dict(status=status,checks=checks,width=n)))
