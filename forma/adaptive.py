"""Evidence-directed search for executable, independently replayable routine previews."""
from __future__ import annotations
from dataclasses import dataclass
from collections import Counter,defaultdict
import re,math,time,ast,itertools,copy
import numpy as np
from scipy.spatial import cKDTree
from . import unified_memory
from . import unified_search as u,unified_rank as rank,concepts as c,unified,lab
from .paths import key,canonical,require
from .tryout import verify

SAFE=(ValueError,TypeError,ArithmeticError,IndexError,KeyError,AttributeError,RecursionError)
def tokens(s):
    return set(re.findall("[a-z]{2,}",re.sub(r"([a-z])([A-Z])",r"\1 \2",s).lower()))


@dataclass
class Proposal:
    text:str
    score:float
    route:str
    operations:tuple
    cost:int
    term:object=None
    def output(self,x):
        if self.term is not None:return u.eval_term(self.term,x)
        return None


@dataclass
class Expr:
    body:str
    values:tuple
    cost:int
    steps:tuple


def pure(values):
    for x in values:
        c.value(x)
        if isinstance(x,str) and len(x)>512:raise ValueError("Text limit")
    return values


def expansions(b,sep):
    v=b.values
    if all(type(x)is str for x in v):
        for op in ("lower","upper","casefold","strip","lstrip","rstrip","swapcase","capitalize","title",
                   "isalpha","islower","isupper","isdecimal","isnumeric","isalnum","isascii","isidentifier",
                   "isspace","isdigit","split","splitlines"):
            yield op,f"({b.body}).{op}()",lambda x,o=op:getattr(x,o)()
        for s in sep:
            if not s:continue
            yield "split",f"({b.body}).split({s!r})",lambda x,s=s:x.split(s)
            for op in ("strip","lstrip","rstrip","removeprefix","removesuffix"):
                yield op,f"({b.body}).{op}({s!r})",lambda x,o=op,s=s:getattr(x,o)(s)
            for z in sep:
                if s!=z:yield "replace",f"({b.body}).replace({s!r}, {z!r})",lambda x,s=s,z=z:x.replace(s,z)
        for op in ("isalnum","isdigit","isalpha","isspace","isascii","isupper","islower"):
            for neg in ("","not "):
                yield op,f"''.join(_c for _c in ({b.body}) if {neg}_c.{op}())",lambda x,o=op,n=neg:"".join(ch for ch in x if bool(getattr(ch,o)())!=bool(n))
    if all(type(x)is list for x in v):
        for s in sep:
            yield "join",f"{s!r}.join({b.body})",lambda x,s=s:s.join(x)
        yield "sorted",f"sorted({b.body})",sorted
        yield "unique",f"list(dict.fromkeys({b.body}))",lambda x:list(dict.fromkeys(x))
        yield "sum",f"sum({b.body})",sum
        for op in ("lower","upper","strip","capitalize","title"):
            yield "map_"+op,f"[_c.{op}() for _c in ({b.body})]",lambda x,o=op:[getattr(a,o)()for a in x]
    if all(type(x) in (str,list)for x in v):
        yield "reverse",f"({b.body})[::-1]",lambda x:x[::-1]
        yield "len",f"len({b.body})",len
        for j in (0,-1):
            yield "item",f"({b.body})[{j}]",lambda x,j=j:x[j]
    if all(type(x)in (int,float)for x in v):
        for op,fn in [("abs",abs),("round",round),("str",str),("int",int)]:
            yield op,f"{op}({b.body})",fn
        if all(type(x)is int for x in v):
            for op in ("bit_count","bit_length"):
                yield op,f"({b.body}).{op}()",lambda x,o=op:getattr(x,o)()
            for op,fn in [("bin",bin),("hex",hex),("oct",oct)]:
                yield op,f"{op}({b.body})",fn


def language(rows,brief,limit=3000):
    """Expand generic pure operations around partial transformations, retaining distinct effects."""
    d=len(rows[0][0])
    goal=tuple(y for x,y in rows)
    hints=tokens(brief)
    chars=Counter(s for x,y in rows for v in x+[y] if type(v)is str for s in v if not s.isalnum())
    sep=list(dict.fromkeys([""," "]+[v for v,n in chars.most_common(7)]))
    seen=set()
    work=0
    answers=[]
    active=[Expr(f"x{j}",tuple(x[j] for x,y in rows),0,())for j in range(d)]
    def merit(p):
        return sum(u.imagine.similarity(v,y)for v,y in zip(p.values,goal))/len(goal)+.035*len(hints&set(p.steps))-.011*p.cost
    for level in range(5):
        bucket=[]
        for old in active:
            for op,body,fn in expansions(old,sep):
                if work>=limit:break
                work+=1
                try:
                    v=tuple(fn(x)for x in old.values)
                    pure(v)
                    h=tuple(u.atom(z)for z in v)
                except SAFE:continue
                if h in seen:continue
                seen.add(h)
                p=Expr(body,v,old.cost+1,old.steps+(op,))
                if all(c.same(x,y)for x,y in zip(v,goal)):
                    src="def compute("+", ".join("x"+str(i)for i in range(d))+"):\n    return "+body+"\n"
                    answers.append(Proposal(src,.83-.055*p.cost+.07*len(hints&set(p.steps)),"compose",p.steps,p.cost))
                bucket.append(p)
            if work>=limit:break
        if work>=limit or not bucket:break
        active=sorted(bucket,key=merit,reverse=True)[:18]
    return answers,work


def checked(text,rows):
    try:return bool(verify(text,rows)["ok"])
    except SAFE+(SyntaxError,RuntimeError,OSError):return False


class Adaptive:
    def __init__(self,student=None,policy=None):
        self.base=student or unified.Student()
        self.policy=policy
        b=self.base.bank
        variance=np.var(b.x,axis=0)
        self.axes=np.argsort(variance)[-24:]
        self.tree=cKDTree(b.x[:,self.axes])

    def retrieve(self,rows,width):
        b=self.base.bank
        k=min(len(b.items),width*3) if width<96 else len(b.items)
        if k==len(b.items):return b.consult(rows)
        x,_=unified_memory.describe(rows)
        point=np.clip((x-b.mu)/b.sd,-4.,4.)
        _,ids=self.tree.query(point[self.axes],k)
        reduced=copy.copy(b)
        reduced.x=b.x[ids]
        reduced.act=b.act[ids]
        reduced.decoded=[b.decoded[i]for i in ids]
        reduced.roles=[b.roles[i]for i in ids]
        return reduced.consult(rows)

    def derive(self,rows,brief,limit,width,extra):
        data=sorted(rows,key=canonical)
        knowledge,freq=self.retrieve(data,width)
        memory,prior=knowledge
        if self.policy:prior=self.policy.guide(brief,data,prior)
        selected=memory[:width]
        terms,stats=u.search(data,(selected,prior),limit)
        proposals=[]
        if terms:
            x=rank.describe(data,terms,stats,prior,freq)
            scores=self.base.model.predict_proba(x)[:,1]
            for i,(t,s) in enumerate(zip(terms,scores)):
                ops=tuple(p.name for p in t.parts()if p.args)
                proposals.append(Proposal(u.print_program(t,len(data[0][0])),float(s),
                    "memory" if i in stats["reused"] else "synthesis",ops,t.size,t))
        if extra:
            more,work=language(data,brief,extra)
            stats["tried"]+=work
            proposals.extend(more)
        if self.policy:self.policy.rank(brief,data,proposals)
        proposals.sort(key=lambda p:(-p.score,p.cost,len(p.text)))
        return list({p.text:p for p in proposals}.values()),stats["tried"]

    def solve(self,brief,visible,mode="adaptive",budgets=None):
        start=time.perf_counter_ns()
        require(2<=len(visible)<=128 and len({key(x)for x,y in visible})==len(visible),"Evidence needs distinct inputs")
        # A separate public check never enters retrieval or selection.
        use=visible[:-1]
        known=use[:min(2,len(use))]
        pool=list(use[len(known):])
        decisions=[]
        asks=[]
        work=0
        def finish(reason,p=None):
            return dict(reason=reason,code=p.text if p else None,route=p.route if p else None,
                        operations=p.operations if p else [],score=p.score if p else None,
                        decisions=decisions,asks=asks,search_work=work,wall=time.perf_counter_ns()-start,
                        evidence=key(visible),check=key(visible[-1]))
        if mode in ("fixed","legacy","wide"):
            known=list(use)
            pool=[]
        levels=budgets or [(550,12,0),(2400,48,950),(7500,96,4600)]
        if mode=="legacy":levels=[(4000,96,0)]
        if mode=="fixed":levels=[(550,12,0)]
        if mode=="wide":levels=[(10450,96,5550)]
        proposals=[]
        for step,(amount,width,extra) in enumerate(levels):
            candidates,cost=self.derive(known,brief,amount,width,extra)
            work+=cost
            entry=dict(step=step,observed=len(known),retrieval=width,tried=cost,candidates=len(candidates))
            decisions.append(entry)
            if not candidates:
                entry["why"]="no consistent program"
                continue
            while pool and candidates:
                def split(k):
                    x=pool[k][0]
                    votes=Counter(u.atom(p.output(x))for p in candidates[:20]if p.term)
                    return len(votes),len(canonical(x))
                j=max(range(len(pool)),key=split)
                before=len(candidates)
                probe=pool.pop(j)
                known=known+[probe]
                candidates=[p for p in candidates if (c.same(p.output(probe[0]),probe[1]) if p.term else checked(p.text,[probe]))]
                asks.append(dict(sample=key(probe),before=before,after=len(candidates)))
            if not candidates:
                entry["why"]="counterexample"
                continue
            proposals=candidates
            uncertain=len(candidates)>1 and candidates[0].score-candidates[1].score<.08
            if uncertain and all(p.term for p in candidates[:6]):
                contexts=[x for x,j,y in rank.probes(known)]
                if contexts:
                    uncertain=any(len({u.atom(p.output(x))for p in candidates[:6]})>1 for x in contexts)
                    entry["disagreement"]=uncertain
            if (uncertain or candidates[0].score<.45 or (not candidates[0].operations and len(known)<3)) and step+1<len(levels):
                entry["why"]="weak or conflicting support"
                continue
            entry["why"]="verify"
            break
        if not proposals or pool:return finish("missing evidence or exhausted search")
        winner=proposals[0]
        if not checked(winner.text,visible):return finish("independent public replay failed")
        return finish("preview",winner)
