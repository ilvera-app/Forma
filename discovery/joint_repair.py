"""Prioritize programs, seek refutations, then recombine partial repairs."""
from .joint_python import make,run,mutations,patch
from .joint_core import Core,features,np,key,require
import warnings,copy

def evaluate_tasks(core,source,public,budget=128,active=True,compose=True,learn=True):
    original=make(source)
    raw=[run(original,p) for p in public]
    fail=[i for i,(ok,_,_)in enumerate(raw)if not ok]
    if not fail:return dict(edits=[],reason="no visible failure",checks=0,log=[],pairs=0)
    controls=[i for i in range(len(public))if i not in fail]
    def coverage(line,group):
        return sum(line in raw[i][1]for i in group)/max(1,len(group))
    def probe(i):
        return "probe/"+str(raw[i][0])+"/"+type(public[i][1]).__name__
    def tag(plan):
        return "edit/"+">".join(e["op"]for e in plan)
    def vector(plan):
        line=plan[-1]["line"]
        belief=plan[-1]["weight"]*.42
        op=tag(plan)
        prior,n=core.prior(op,belief)
        group,ng=core.prior(op.split("/")[1],belief)
        known=coverage(line,fail)
        guard=coverage(line,controls)
        return (belief,.5*(prior+group),.5*(n+ng),known,1-guard,
                        min(1,sum(len(e["text"])for e in plan)/48))
    singles=[[e]for e in mutations(source)if coverage(e["line"],fail)]
    queue=singles.copy()
    seen=set()
    progress=[]
    log=[]
    probes=0
    pairs=0
    answer=[]
    def combine():
        extra=[]
        for _,p in sorted(progress,key=lambda v:-v[0])[:6]:
            e=p[0]
            for (f,)in singles:
                if e["hi"]<=f["lo"]or f["hi"]<=e["lo"]:
                    pair=[e,f]
                    label=key(sorted(pair,key=lambda v:v["lo"]))
                    if label not in seen:
                        seen.add(label)
                        extra.append(pair)
        return extra
    paired=False
    while probes<budget:
        if compose and not paired and (not queue or probes>=budget*.65):
            paired=True
            queue=combine()+queue
        if not queue:break
        x=features(*zip(*(vector(p)for p in queue)))
        idx=int(core.order(x)[0])
        plan=queue.pop(idx)
        if len(plan)>1:pairs+=1
        left=list(range(len(public)))
        observed=[]
        changed=False
        try:
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                fn=make(patch(source,plan))
        except (SyntaxError,ValueError,TypeError):
            fn=None
        if fn is None:probes+=1
        while fn is not None and left and probes<budget:
            i=core.check(left,probe)if active else left[0]
            left.remove(i)
            ok,_,code=run(fn,public[i])
            changed|=raw[i][2]!=code
            observed.append([i,ok])
            probes+=1
            if learn:core.remember(probe(i),ok)
            if not ok:break
        passed=bool(observed and not left and all(ok for i,ok in observed))
        solved=sum(ok and i in fail for i,ok in observed)
        if len(plan)==1 and changed:progress.append((solved+sum(ok for i,ok in observed)*.01,plan))
        if learn and (not observed or passed or not observed[-1][1]):
            reward=.8*float(passed)+.2*solved/len(fail)
            core.observe(x[idx],reward)
            core.remember(tag(plan),reward)
            core.remember(tag(plan).split("/")[1],reward)
        log.append(dict(plan=plan,checks=observed,passes=passed))
        if passed:
            answer=plan
            break
    return dict(edits=answer,reason="verified visible"if answer else "unresolved",checks=probes,log=log,pairs=pairs)
