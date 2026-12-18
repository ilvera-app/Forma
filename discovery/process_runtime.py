"""Opt-in local runtime. One writer and one journal per world and command vocabulary."""
from discovery.frontier import explore,memory
from discovery.path_value import compile_model,restore,load_policy,D,inputs,torch,np
from discovery.relation_memory import Relational
from forma.paths import read,key,require,seal,Path,component_name

class Persistent:
    def __init__(self,root,world,commands):
        self.home=Path(root)/component_name(world)
        self.commands=list(map(int,commands))
        require(len(self.commands)==len(set(self.commands))==4 and all(0<=c<16 for c in self.commands),"commands")
        self.book=memory()
        self.head=None
        self.version=0
        self.model=restore()
        self.priority=load_policy()
        self.weights=read(D/"frontier/4.json")["weights"]
        for file in sorted(self.home.glob("episode-*.json")):
            require(file==self.file(),"gap")
            record=read(file)
            data=record["body"]
            require(key(data)==record["digest"]and data["parent"]==self.head and data["commands"]==self.commands,"invalid history")
            self.book=data["memory"]
            self.head=record["digest"]
            self.version+=1
    def file(self):
        return self.home/f"episode-{self.version:08d}.json"
    def forecast(self):
        require(bool(self.book["edges"]),"observe first")
        grid=inputs(self.commands)
        from discovery.path_value import S
        law=Relational((grid[4*s+a],S[t])for s,a,t in self.book["edges"])
        return law.predict(grid).reshape(256,4,8)
    def solve(self,start,goal,examples,probe,budget=192):
        start,goal,budget=map(int,(start,goal,budget))
        require(min(start,goal,budget)>=0 and max(start,goal)<256,"range")
        obs=[list(map(int,r))for r in examples]
        require(len(obs)==32 and len({(s,a)for s,a,t in obs})==32,"32 distinct current observations")
        require(all(0<=s<256 and 0<=a<4 and 0<=t<256 for s,a,t in obs),"edge")
        def observe(s,a):
            t=probe(s,a)
            require(isinstance(t,(int,np.integer)) and 0<=t<256,"invalid probe")
            return int(t)
        values=self.priority.priorities(compile_model(self.model,self.commands,obs),goal)
        result,after=explore(start,goal,4,obs,self.book,observe,budget,values,self.weights)
        body=dict(parent=self.head,commands=self.commands,start=start,goal=goal,budget=budget,
                  observations=obs,result=result,memory=after)
        record=dict(digest=key(body),body=body)
        seal(self.file(),record)
        self.head=record["digest"]
        self.book=after
        self.version+=1
        return result
