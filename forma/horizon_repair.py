"""Unmarked repair. Search at most two AST substitutions without an oracle for locations or count."""
import ast, math, time, itertools
from .operations import Retriever, holes, operation, replace, FAMILIES
from .paths import key, require, canonical
from . import lab


def edit(text,changes):
    tree=ast.parse(text)
    slots=list(holes(tree))
    for pos,value in changes:
        node,kind=slots[pos]
        replace(node,kind,value)
    return ast.unparse(tree)


class Diagnosis:
    def __init__(self,index,policy=None):
        self.selector=Retriever(index,policy)

    def options(self,text,name,brief):
        ranked=[]
        for i,(node,kind) in enumerate(holes(ast.parse(text))):
            current=operation(node,kind)
            if current not in FAMILIES[kind]:continue
            job=dict(brief=brief,name=name,kind=kind,hole=i,masked=text)
            alternatives=self.selector.rank(job)
            if not alternatives:continue
            likelihood={v:z for v,_,z in alternatives}
            peak=max(likelihood.values())
            gap=peak-likelihood.get(current,peak-7.)
            # Calibrate between syntactic families by normalizing the local logits.
            norm=math.log(sum(math.exp(s-peak) for s in likelihood.values()))
            for v,_,s in alternatives[:24]:
                if current!=v:ranked.append((s-peak-norm+.65*min(gap,12.),(i,v)))
        return sorted(ranked,key=lambda p:(-p[0],p[1]))

    def solve(self,text,name,brief,rows):
        lab.limits(text,name)
        require(len(rows)>=3 and len(set(key(x)for x,y in rows))==len(rows),"Need distinct public evidence")
        calls=[x for x,y in rows]
        expected=[y for x,y in rows]
        known=expected[:-1]
        stage=[]
        work=0
        start=time.perf_counter_ns()
        def finish(reason,code=None,edits=()):
            return dict(reason=reason,code=code,edits=edits,stages=stage,work=work,
                        ns=time.perf_counter_ns()-start,evidence=key(rows))
        def verify(body,edits):
            (reply,),cost=lab.execute([body],name,calls,mode="exact")
            if reply.matched(expected):return finish("checked",body,edits)
            return finish("independent public failure")
        (base,),_=lab.execute([text],name,calls[:-1],mode="exact")
        if base.matched(known):return verify(text,())
        ranked=self.options(text,name,brief)
        credit={}
        def evaluate(items,tag):
            nonlocal work
            if not items:return
            prepared=[]
            for score,edits in items:
                code=edit(text,edits)
                try:lab.limits(code,name)
                except (ValueError,TypeError,SyntaxError,RuntimeError):continue
                prepared.append((code,edits))
            if not prepared:return
            replies,fees=lab.execute([code for code,e in prepared],name,calls[:-1],mode="exact",size=24)
            work+=len(prepared)
            surviving=[]
            for (code,edits),reply in zip(prepared,replies):
                if len(edits)==1:
                    flags=reply.flags(known)
                    credit[edits[0]]=(sum(flags)+.1*sum(r["ran"]for r in reply.results))/len(known)
                if reply.matched(known):surviving.append((code,edits))
            stage.append(dict(action=tag,n=len(prepared),fits=len(surviving),receipt=fees["receipt"]))
            if surviving:return verify(*surviving[0])
        for left,right in ((0,6),(6,24)):
            answer=evaluate([(v,(e,))for v,e in ranked[left:right]],"single")
            if answer:return answer
        pairs=[]
        for (z,a),(v,b) in itertools.combinations(ranked[:24],2):
            if a[0]==b[0]:continue
            gain=credit.get(a,0)+credit.get(b,0)
            pairs.append((z+v+2.*gain,(a,b)))
        pairs.sort(key=lambda t:-t[0])
        for left,right in ((0,12),(12,48)):
            answer=evaluate(pairs[left:right],"joint")
            if answer:return answer
        return finish("no verified repair")


def preview(source,name,brief,rows,weights=None):
    """Describe a single pure function. Never import or change the supplied program."""
    from .paths import STATE,read
    from .horizon_policy import Policy
    model=Policy(weights)if weights else None
    prior=read(STATE/"horizon/operation-prior.json")["index"]
    return Diagnosis(prior,model).solve(source,name,brief,rows)


if __name__=="__main__":
    import argparse,json
    from pathlib import Path
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("source",type=Path)
    p.add_argument("name")
    p.add_argument("brief")
    p.add_argument("examples",type=Path)
    p.add_argument("--weights",type=Path)
    args=p.parse_args()
    print(json.dumps(preview(args.source.read_text(encoding="utf-8"),args.name,args.brief,
                  json.loads(args.examples.read_text(encoding="utf-8")),args.weights),indent=2))
