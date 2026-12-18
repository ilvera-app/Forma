"""Opt-in batched continual learning. Keep costly consolidation off the proposal path."""
from .constrained_fit import Constrained
from .structural_growth import P,D,np,UTILITY
from .structural_search import solve
from .replay_index import ReplayIndex
from .delta_code import model,mutations,patch,options,ast
from forma.paths import read,key,seal,sha,Path,require
from threadpoolctl import threadpool_limits

class Learner:
    """Single writer. Identity is a local session directory. Verify in an isolated process."""
    def __init__(self,home):
        self.home=Path(home)
        self.file=P/"restart/constrained-5.npz"
        self.head=read(P/"restart/pred.json")["constrained"][-1]["sha"]
        require(sha(self.file)==self.head,"initial checkpoint")
        self.offset=0
        self.version=0
        for f in sorted(self.home.glob("round-*.json")):
            item=read(f)
            require(self.commit_path()==f and item["parent"]==self.head,"journal")
            self.offset=item["stop"]
            self.head=sha(f)
            self.file=self.home/(f.stem+".npz")
            require(item["weights"]==sha(self.file),"invalid weights")
            self.version+=1
        self.count=len(list(self.home.glob("probe-*.json")))
        require(self.count>=self.offset,"missing observations")
        self.policy=Constrained()
        with np.load(self.file,allow_pickle=False)as data:self.policy.w=data["w"]
        self.rules=None
        self.replay=ReplayIndex()
    def rerank(self,source,bits,visits,candidates):
        """Refresh priorities after learning. Candidate results still require verification."""
        with threadpool_limits(limits=1):
            x=self.replay.get(source,(bits,visits),candidates)
            return np.argsort(-self.policy.rank(x),kind="stable").tolist()
    def commit_path(self):return self.home/f"round-{self.version:08d}.json"
    def probe_path(self,n):return self.home/f"probe-{n:08d}.json"
    def propose(self,source,bits,visits,verify,budget=40,expanded=False):
        require(len(bits)>0 and all(t in (0,1)for t in bits)and len(visits)in (0,len(bits)),"invalid suite")
        require(isinstance(budget,int)and budget>=0,"budget")
        actions=[]
        for e in mutations(source):
            try:ast.parse(patch(source,[e]))
            except (ValueError,SyntaxError):continue
            actions.append(e)
        if expanded:
            if self.rules is None:self.rules=model()
            actions.extend(options(source,0,self.rules,actions))
        def probe(ids):
            values,done=verify(patch(source,[actions[j]for j in ids]))
            require(type(done)is bool and all(t in (0,1)for t in values)and len(values)<=len(bits),"observations")
            require(not done or len(values)==len(bits),"incomplete")
            return values,done
        with threadpool_limits(limits=1):
            result,batch=solve(self.policy,source,(bits,visits),actions,probe,budget=budget)
        result["edits"]=[actions[j]for j in result["choice"]]
        if batch is not None:
            x,y=batch
            content=dict(parent=self.head,x=x.tolist(),y=y.tolist(),source=key(source),result=result)
            seal(self.probe_path(self.count),dict(data=content,digest=key(content)))
            self.count+=1
        return result
    def consolidate(self):
        if self.count==self.offset:return None
        net=Constrained.restore(self.file)
        samples=[]
        before=net.w@UTILITY
        for i in range(self.offset,self.count):
            record=read(self.probe_path(i))
            v=record["data"]
            require(record["digest"]==key(v)and v["parent"]==self.head,"evidence")
            x,y=np.array(v["x"]),np.array(v["y"])
            net.observe(x,y)
            prior=net.count
            net.protect(x,y)
            if net.count==prior:samples.append((x,y))
        with threadpool_limits(limits=1):net.consolidate()
        for x,y in samples:net.protect(x,y)
        f=self.commit_path()
        weight=net.store(self.home/(f.stem+".npz"))
        summary=dict(parent=self.head,weights=weight,stop=self.count,protected=net.count,
                     movement=float(np.linalg.norm(net.w@UTILITY-before)))
        self.head=seal(f,summary)
        self.file=self.home/(f.stem+".npz")
        self.offset=self.count
        self.policy.w=net.w
        self.version+=1
        return summary
