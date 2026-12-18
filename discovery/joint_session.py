"""Experimental single-writer journal. All domains update one shared value model.
The user supplies a world-scoped verifier. Internal transitions never certify an action."""
from .joint_core import Core,features,np,read,seal,key,require,P,D
from .joint_goals import Agenda
from .joint_python import mutations,patch
from .frontier import explore,memory
from .path_value import load_policy,restore,compile_model,inputs,S,codes
from .relation_memory import Relational
from forma.paths import Path,sha
import ast

class Session:
    def __init__(self,root,initial=None):
        self.home=Path(root)
        state=initial or {"core":read(P/"model4.json")["state"]}
        self.head=key(state)
        self.index=0
        self.worlds={}
        for f in sorted(self.home.glob("step-*.json")):
            row=read(f)
            require(f==self.file()and row["parent"]==self.head,"broken history")
            if "world"in row:self.worlds[row["world"]]=row["book"]
            state=row["learned"]
            self.head=sha(f)
            self.index+=1
        self.agenda=Agenda(state)
        self.net=None
    def file(self):
        return self.home/f"step-{self.index:06d}.json"
    def commit(self,result,**extra):
        record=dict(parent=self.head,learned=self.agenda.export(),result=result,**extra)
        self.head=seal(self.file(),record)
        self.index+=1
    def repair(self,source,baseline_bits,verify,budget=40):
        # verify receives candidate Python text and returns a pass vector and completion flag.
        # Execute it in the caller's isolated test environment.
        actions=[]
        for e in mutations(source):
            try:ast.parse(patch(source,[e]))
            except SyntaxError:continue
            actions.append(e)
        def run(ids):
            bits,done=verify(patch(source,[actions[j]for j in ids]))
            require(all(t in (0,1)for t in bits)and isinstance(done,bool),"invalid result")
            if done:require(len(bits)==len(baseline_bits),"incomplete result")
            return bits,done
        result=self.agenda.solve(source,actions,baseline_bits,lambda i:run([i]),run,budget)
        result["edits"]=[actions[j]for j in result["chosen"]]
        self.commit(result,source=key(source))
        return result
    def choose(self,x,z,r,q,guard=True):
        from . import joint_choice
        if not hasattr(joint_choice,"agent"):joint_choice.start()
        x,z,r,q=(np.asarray(a)[None]for a in [x,z,r,q])
        data,_,_=joint_choice.proposals(x,z,r,q)
        current=self.agenda.core
        alpha=1.
        old=Core(read(P/"model4.json")["state"])
        if guard:
            bank=read(P/"retention/calibration.json")
            inputs0=np.array(bank["x"])
            y=np.array(bank["y"])
            a=old.predict(inputs0)[0]
            b=current.predict(inputs0)[0]
            def hits(v):return y[np.arange(len(y)),v.argmax(1)].sum()
            for alpha in [1.,.5,.25,.125,0.]:
                pred=a+(b-a)*alpha
                if ((pred-y)**2).mean()<=((a-y)**2).mean()and hits(pred)>=hits(a):break
        base=old.predict(data)[0]
        return int((base+alpha*(current.predict(data)[0]-base)).argmax()),alpha
    def route(self,identity,commands,start,goal,obs,verify,budget=192,learn=True):
        if self.net is None:
            self.net=restore()
            self.value=load_policy()
            self.weights=read(D.parent/"process-v1/frontier/4.json")["weights"]
        commands=list(map(int,commands))
        require(len(commands)==4 and len(set(commands))==4 and min(commands)>=0 and max(commands)<16,"vocabulary")
        world=key([identity,commands])
        book=self.worlds.get(world,memory())
        edges={(s,a):t for s,a,t in book["edges"]}
        examples=[list(map(int,t))for t in obs]
        require(len(examples)==32 and len({(s,a)for s,a,t in examples})==32,"32 distinct edges")
        edges.update({(s,a):t for s,a,t in examples})
        grid=inputs(commands)
        # Combine context-tree and neural predictions derived from current and previous evidence.
        # Memories never grant free transitions.
        mu=compile_model(self.net,commands,examples)
        law=Relational((grid[4*s+a],S[t])for (s,a),t in edges.items())
        rel=law.predict(grid).reshape(256,4,8)
        prior=self.value.priorities(mu,goal)
        alt=self.value.priorities(rel,goal)
        sigmoid=lambda t:1/(1+np.exp(-np.clip(t,-25,25)))
        confidence=abs(rel).mean(-1)
        support=np.zeros_like(prior)
        for s,a in edges:support[s,a]=1.
        agreement=((rel>0)==(mu>0)).mean(-1)
        x=features(sigmoid(prior),sigmoid(alt),confidence,support,agreement,1-confidence)
        core=self.agenda.core
        forecast,sd=core.predict(x)
        mix=np.clip(forecast+.1*sd,.01,.99)
        value=.5*prior+.5*np.log(mix/(1-mix))
        def probe(s,a):
            t=verify(s,a)
            require(isinstance(t,(int,np.integer))and 0<=t<256,"invalid observation")
            return int(t)
        result,after=explore(int(start),int(goal),4,examples,book,probe,budget,value,self.weights)
        if learn and result["calls"]:
            # Estimate membership in the route found, not whether another route exists.
            positive={(s,a)for s,a,t in result["path"]or []}
            for s,a,t in result["calls"]:
                core.remember("predict/"+str(a),int(codes(rel[s,a])==t))
                if positive:core.observe(x[s,a],float((s,a)in positive),weight=.05)
        self.commit(result,world=world,book=after,observations=examples,start=int(start),goal=int(goal))
        self.worlds[world]=after
        return result
