"""Local predictive distinctions over a shared observation stream. No target state IDs."""
from . import dynamics as d
from .paths import require


class LocalStudent(d.Student):
    """Distinguish two histories in their current context, not in every context."""
    def __init__(self,reader):
        super().__init__(reader)
        self.tree={"test":(),"children":{}}

    def leaf(self,x):
        node=self.tree
        while "test" in node:
            y=self.reader(x+node["test"])
            branches=node["children"]
            if y not in branches:
                if x==():
                    j=0
                else:
                    if len(self.access)>=self.limit:
                        raise d.Exhausted("Too many states")
                    j=len(self.access)
                    self.access.append(x)
                branches[y]={"state":j}
            node=branches[y]
        return node

    def close(self):
        self.leaf(())
        output=[]
        edges=[]
        for i,x in enumerate(self.access):
            require(self.leaf(x)["state"]==i,"History lost its own state")
            output.append(self.reader(x))
            edges.append(tuple(self.leaf(x+(a,))["state"] for a in self.alphabet))
        model=d.Dynamics(tuple(output),tuple(edges))
        # Splitting a leaf can change which path first reaches other leaves.
        # Each retained representative still classifies to its own leaf.
        self.model=model
        if self.initial is None:
            self.initial=model
        self.changed.append(dict(cost=self.reader.cost,states=len(model),model=model.identity))
        return model

    def split(self,seq,source):
        model=self.model
        expected,actual=model.forecast(seq),self.reader(seq)
        require(expected!=actual,"Split without a counterexample")
        path=[0]
        for a in seq:
            path.append(model.transitions[path[-1]][a])
        def result(i):
            return self.reader(self.access[path[i]]+seq[i:])
        lo,hi=0,len(seq)
        while hi-lo>1:
            mid=(lo+hi)//2
            if result(mid)==actual:lo=mid
            else:hi=mid
        left=self.access[path[lo]]+(seq[lo],)
        right=self.access[path[hi]]
        test=seq[hi:]
        node=self.leaf(right)
        require(self.leaf(left) is node and result(lo)!=result(hi) and test,"Absent local contrast")
        saved=node.pop("state")
        node.update(test=test,children={result(hi):{"state":saved}})
        self.leaf(left)
        self.dimensions.append(test)
        self.refuted.append(dict(trace=seq,source=source,previous=model.identity,expected=expected,
                observed=actual,left=left,right=right,distinction=test,
                left_observed=result(lo),right_observed=result(hi)))
        require(len(self.close())>len(model),"Failed to split")
