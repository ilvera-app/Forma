"""Goal-set search over public evidence. Each query pays for one program execution."""
from .joint_core import Core,features,np,key,require
from .joint_python import patch
from collections import Counter
import ast,math

class Agenda:
    def __init__(self,state=None):
        state=state or {}
        self.core=Core(state.get("core"))
        self.loss=list(state.get("loss",[0.,0.,0]))
        self.solved=state.get("solved",0)
    def export(self):
        return dict(core=self.core.export(),loss=self.loss,solved=self.solved)
    def solve(self,source,actions,initial,probe,pair_probe,budget=40,learn=True,hierarchy=True):
        target={i for i,v in enumerate(initial)if not v}
        preserve=set(range(len(initial)))-target
        if not target:return dict(reason="no goal",chosen=[],trace=[])
        # Reuse an abstract edit in similar syntax, without storing raw programs.
        def context(e):
            text=source[e["lo"]:e["hi"]]
            try:
                expr=ast.parse(text.strip(),mode="eval").body
                shape=type(expr).__name__+"."+type(getattr(expr,"op",None)).__name__
            except SyntaxError:shape="statement"
            return "syntax/"+shape+"/"+e["op"]
        tags=[context(e)for e in actions]
        facts={}
        trace=[]
        pending=list(range(len(actions)))
        used=set()
        proposals=[]
        seen=Counter()
        def info(j):
            e=actions[j]
            prior=e["weight"]*.42
            name="edit/"+e["op"]
            p,c=self.core.prior(name,.1)
            q,d=self.core.prior(tags[j],p)
            novelty=1/(1+seen[e["line"]])
            return (prior,(p+q)*.5,max(c,d),novelty,1/(1+seen[e["op"]]),min(1,len(e["text"])/48))
        def disjoint(i,j):
            a,b=actions[i],actions[j]
            return a["hi"]<=b["lo"]or b["hi"]<=a["lo"]
        while len(trace)<budget and (pending or proposals):
            if proposals and hierarchy:
                _,i,j=max(proposals)
                proposals.remove((_,i,j))
                pair=[i,j]
                response=pair_probe(pair)
            else:
                x=features(*zip(*(info(j)for j in pending)))
                mu,sigma=self.core.predict(x)
                a,b,n=self.loss
                # Causal error comparison controls how much confidence to lend the shared model.
                trust=1/(1+math.exp(min(30,max(-30,(a-b)/max(1,n)*15))))
                prior=x[:,1]
                merit=prior*(1-trust)+trust*np.clip(mu,0,1)+.12*x[:,2]+.12*x[:,4]+.08*x[:,5]+.05*sigma
                idx=int(merit.argmax())
                j=pending.pop(idx)
                pair=[j]
                response=probe(j)
                seen[actions[j]["line"]]+=1
                seen[actions[j]["op"]]+=1
            bits,done=response or ([],False)
            passed={k for k,t in enumerate(bits)if t}
            fixed=passed&target
            lost=preserve-passed
            ok=bool(done and passed.issuperset(set(range(len(initial))))and all(bits))
            trace.append(dict(actions=pair,verified=ok,fixed=sorted(fixed),lost=sorted(lost)))
            value=float(ok)*.75+.25*len(fixed)/len(target)*(1-len(lost)/max(1,len(preserve)))
            if len(pair)==1:
                if learn:
                    self.loss[0]+=float((mu[idx]-value)**2)
                    self.loss[1]+=float((prior[idx]-value)**2)
                    self.loss[2]+=1
                    self.core.observe(x[idx],value)
                    for tag in [tags[j],"edit/"+actions[j]["op"]]:self.core.remember(tag,value)
                if hierarchy and fixed and done and not lost and not ok:
                    for i,sub in facts.items():
                        if not disjoint(i,j)or not (sub-fixed and fixed-sub):continue
                        name="chain/"+actions[i]["op"]+">"+actions[j]["op"]
                        likelihood,_=self.core.prior(name,.1)
                        proposals.append((len(sub|fixed)+likelihood,i,j))
                    facts[j]=fixed
            elif learn:
                self.core.remember("chain/"+">".join(actions[k]["op"]for k in pair),value)
            if ok:
                self.solved+=1
                return dict(chosen=pair,trace=trace,reason="visible pass")
        return dict(chosen=[],trace=trace,reason="unresolved")
