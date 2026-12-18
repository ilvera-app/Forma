"""A narrow, nonverbal research API. Callers supply resettable observations and preference feedback."""
from dataclasses import dataclass
from .challenge import cautious,inspect
from .intent_probe import infer
from forma.paths import require

@dataclass
class Mind:
    axes:dict|None=None

    def snapshot(self):
        return {str(k):list(v)for k,v in (self.axes or {}).items()}

    @classmethod
    def restore(cls,data):
        require(not data or (set(data)==set(map(str,range(12))) and
            len({len(v)for v in data.values()})==1 and all(0<len(v)<=4 and len(set(v))==len(v)
            and all(type(i)is int and 0<=i<12 for i in v)for v in data.values())),"invalid coordinates")
        return cls({int(k):tuple(v)for k,v in data.items()}or None)

    def episode(self,pool,probe,requests,seed,learn=True):
        """One new six-action environment. An action can be measured at any state in pool.
        Requests supply (start, accepted example, action costs, hypothetical rating function).
        A missing rating means infeasible. A higher number is better. No path is executed.
        """
        require(len(pool)>=200 and len(set(pool))==len(pool) and all(0<=x<4096 for x in pool),"invalid states")
        goals=[]
        questions=[]
        for i,(start,example,cost,rate)in enumerate(requests):
            require(len(cost)==6 and all(type(v)is int and 0<v<1000 for v in cost),"invalid costs")
            require(0<=start<4096 and 0<=example<4096,"invalid request")
            trace=infer(start,example,list(cost),rate,seed+i,"active")
            goals.append(trace[-1])
            questions.append(len(trace))
        log=[([],[])for _ in range(6)]
        def observe(a,x):
            require(x in pool and 0<=a<6 and x not in log[a][0],"bad query")
            y=probe(a,x)
            require(type(y)is int and 0<=y<4096,"bad observation")
            log[a][0].append(x)
            log[a][1].append(y)
            return y
        _,paths,history=cautious(self.axes,pool,observe,goals,seed)
        if learn and any(paths):
            lens,share,model,ready=inspect(log,self.axes)
            if ready and share:self.axes=lens
        return dict(plans=paths,intents=goals,questions=questions,history=history,
                    probes=sum(len(x)for x,y in log),memory=self.snapshot())
