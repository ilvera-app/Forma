"""Post-study check for rival explanations lost by merging equal training outputs."""
import itertools,ast,collections,math
from .project_mind import safe,decode,UNARY,prims,signature
from forma.paths import *

def perturb(v):
    if type(v)is str:
        # Derive probes without a project name, library implementation or labels.
        yield from [v[::-1],v.upper(),v.lower(),v[:-1],v[1:],v+" ",v+"0","",v+v]
        for j in range(min(len(v),8)):
            for c in ("a","0"," ",v[0],v[-1],""):
                yield v[:j]+c+v[j+1:]
    elif type(v)in (tuple,list):
        for j in range(min(len(v),3)):
            for a in perturb(v[j]):yield type(v)([*v[:j],a,*v[j+1:]])
    elif type(v)in (int,float):yield from [0,1,-1,v+1,v-1]
    elif type(v)is bool:yield not v

def disagreement(visible,proposed):
    if not proposed:return None
    rows=decode(visible)
    xs=[x for x,y in rows]
    labels=[repr(y)for x,y in rows]
    probes={}
    for x in xs:
        for i,v in enumerate(x):
            for a in perturb(v):
                q=(*x[:i],a,*x[i+1:])
                if q not in xs:probes[repr(q)]=q
    def supported(v):
        if type(v)in (tuple,list):return all(map(supported,v))
        if type(v)is str:return len(v)>=2
        return True
    extra=sorted((x for x in probes.values()if supported(x)),key=lambda x:(len(repr(x)),key(x)))[:40]
    if not extra:return None
    answers=tuple(safe(proposed,u)for u in extra)
    bank={answers:proposed}
    stack=[("copy",j)for j in range(len(xs[0]))]
    seen=set()
    for _ in range(5):
        new=[]
        for p in stack:
            train=[safe(p,x)for x in xs]
            if None in train:continue
            outputs=tuple(safe(p,x)for x in extra)
            sig=(tuple(train),outputs)
            if sig in seen:continue
            seen.add(sig)
            if train==labels:bank.setdefault(outputs,p)
            if len(new)>=100:continue
            try:first=ast.literal_eval(train[0])
            except Exception:continue
            new.append((p,first))
        stack=[("compose",p,op)for p,v in new for op in prims(v)]
    # Another language of hypotheses: recurring values, tokens and delimiters.
    if all(type(y)is bool for x,y in rows):
        for j in range(len(xs[0])):
            def text(x):
                v=x[j]
                while type(v)in (tuple,list)and len(v)==1:v=v[0]
                return str(v)
            vocab=sorted(set("".join(text(x)for x in xs)))[:64]
            for token in vocab:
                for neg in [True,False]:
                    def vote(x):return repr((token in text(x))!=neg)
                    if [vote(x)for x in xs]==labels:
                        bank.setdefault(tuple(vote(x)for x in extra),("presence",j,token,neg))
    if len(bank)<2:return None
    def score(i):
        counts=collections.Counter(o[i]for o in bank if o[i]is not None)
        return sum(counts.values())-max(counts.values(),default=0)
    i=max(range(len(extra)),key=score)
    if not score(i):return None
    pairs={}
    for outputs,p in bank.items():
        if outputs[i]is not None:pairs.setdefault(outputs[i],p)
    return dict(probe=repr(extra[i]),rivals=len(bank),predictions=pairs)

if __name__=="__main__":
    root=STATE/"specification"
    dest=HOME/"results/specification"
    cases=read(root/"public.json")
    trials=read(dest/"lock.json")
    findings=[]
    for i,c in enumerate(cases):
        f=root/"pred"/f"{i:03}.json"
        require(sha(f)==trials[i],"changed")
        p=read(f)["results"]["online"]["program"]
        if p:
            witness=disagreement(c["visible"],p)
            findings.append(dict(i=i,witness=witness))
    seal(dest/"ambiguity-typed.json",dict(files=sha(__file__),examples=findings))
    print(len(findings),sum(bool(x["witness"])for x in findings),[(x["i"],bool(x["witness"]))for x in findings if x["i"]>=70])
