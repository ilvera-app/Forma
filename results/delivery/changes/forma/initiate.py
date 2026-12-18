"""Reason about a first change with a memory of earlier transformations.

No benchmark task or solution identifier enters ranking. A line location
is optional, and its use is recorded. Rewriting remains a hypothesis.
"""
from __future__ import annotations

import ast
import heapq
import math
from collections import Counter,defaultdict
import re
import difflib
from functools import cached_property, lru_cache

import numpy as np

from .analogy import (Edit,Proposal,category,split,shape,fragment,original,propose,
                     observations,overlap,iou,indent)
from .paths import MODELS,read,key,digest,require,sha
from .mind import Mind,features
from .project import parse_python
from .measure import terms


def broad(brief,text,lo=1,hi=None):
    """Select a source site from the project text and visible wording alone."""
    lines=text.splitlines()
    q=terms(brief)
    seen=Counter()
    docs=[]
    where=[]
    for i,line in enumerate(lines,1):
        if not lo<=i<=(hi or len(lines)) or not line.strip() or len(line)>512 or line.lstrip().startswith("#"):
            continue
        row=terms(line)
        seen.update(set(row))
        docs.append(row)
        where.append(i)
    n=len(docs)
    if not n:
        return [],np.empty((0,176),dtype="f")
    tokens=[]
    fields=[]
    for d,i in zip(docs,where):
        line=lines[i-1]
        here=set(d)&set(q)
        weights=[math.log((n+.5)/(seen[w]+.25))*math.log1p(q[w])for w in sorted(here)]
        summary=[sum(weights),max(weights,default=0),len(here),len(here)/max(1,len(q)),len(here)/max(1,len(d)),
              sum(len(w)>4 for w in here),sum(d.values()),len(d),len(line),len(line.strip()),len(indent(line)),
              i/max(len(lines),1),sum(v in brief for v in split(line) if len(v)>2)]
        t=split(line)
        for k in ("name","number","string","(",")","[","]","{","}","=","==","!=",".",",",":","<",">","-","+",
                  "*","**","/","|","&","@","%","->"):
            summary.append(sum(category(v)==k for v in t))
        summary.extend([int(any(w in t for w in g))for g in (("if","elif","else"),("def","class"),("return","yield"),
                      ("from","import"),("for","in","while"),("and","not","or"),("raise","try","except"),
                      ("True","False","None"),("assert",))])
        summary.extend([min((seen[w] for w in d),default=0),max((seen[w] for w in d),default=0),
                     len(t),len(set(t))/max(1,len(t)),i==lo,i==hi])
        fields.append(summary)
    z=np.asarray(fields,"f")
    surroundings=[]
    for radius in (1,3,7):
        total=np.cumsum(np.vstack((np.zeros((1,5)),z[:,:5])),axis=0)
        k=np.arange(n)
        surroundings.append(total[np.minimum(n,k+radius+1)]-total[np.maximum(0,k-radius)]-z[:,:5])
    x=np.log1p(np.maximum(0,np.hstack([z,*surroundings]))).astype("f")
    relative=(x-x.mean(0))/np.maximum(.3,x.std(0))
    return where,features(np.hstack([x,relative]))


class Examples:
    def __init__(self,records):
        self.records=records
        self.rules=[Edit(r["old"],r["new"],r["path"],r["line"])for r in records]
        self.count=len(records)
        self.old=[set(t.before)for t in self.rules]
        self.context=[fragment(r["brief"])for r in records]
        self.action=[set(t.added)for t in self.rules]
        self.changed=[set(t.removed)for t in self.rules]
        self.frequency=Counter((r.removed,r.added) for r in self.rules)
        self.df=Counter(v for words in self.old for v in words)
        self.positions=defaultdict(list)
        for k,words in enumerate(self.old):
            for token in words:
                self.positions[token].append(k)

    @classmethod
    def load(cls):
        path=MODELS/"transformations.json"
        records=read(path)["training"]
        return cls(records)

    def neighbors(self,old,brief,max_count):
        token=set(split(old))
        query=fragment(brief)
        options=set(i for v in token for i in self.positions[v])
        scored=[]
        weights={v:math.log1p(self.count/max(1,self.df[v]))for v in token}
        for j in sorted(options):
            visible=token&self.old[j]
            n=len(visible)
            ratio=n/max(1,len(token|self.old[j]))
            lex=iou(query,self.context[j])
            op=overlap(self.changed[j],token)
            trigger=sum(weights[v]for v in sorted(visible))/max(1.,sum(weights.values()))
            vote=overlap({k for k in self.action[j]if len(k)>2},set(split(brief)))
            freq=self.frequency[self.rules[j].removed,self.rules[j].added]
            rank=1.6*ratio+trigger+.4*op+.85*lex+.72*vote+.055*math.log1p(freq)
            scored.append((rank,j,(ratio,lex,op,trigger,vote,freq)))
        return heapq.nlargest(max_count,scored)

    def propose(self,old,brief,path,line,budget=60):
        options={}
        for rank,i,extra in self.neighbors(old,brief,budget):
            seed=self.rules[i]
            variants=propose(seed,old,path,line,maximum=3,loose=True)
            for p in variants:
                score=rank+p.prior*.35
                tag=split(p.edit.new)
                prior=options.get(tag)
                count=prior[3]+1 if prior else 1
                if prior and prior[0]>=score:
                    options[tag]=(*prior[:3],count,prior[-1])
                else:
                    options[tag]=score,p,[*extra,i],count,seed
        return sorted(options.values(),key=lambda t:-(t[0]+.14*math.log1p(t[3])))


def identifier_edits(text,path,line,brief,limit=40):
    """Hypotheses that bind a local identifier or scalar value to a mentioned participant.

    Values must already be visible in the request or in another source line.
    """
    from .analogy import TOKEN
    lines=text.splitlines()
    src=lines[line-1]
    near=" ".join(lines[max(0,line-8):line-1]+lines[line:line+7])
    visible=Counter(split(near))
    context=set(split(text[:100000]))
    words=set(split(brief))
    allowed={t for t in (words|visible.keys()) if t in context or t in words and (
        "_"in t or any(x.isupper()for x in t[1:])or t.isdecimal()or t[0]in "'\"")}
    possible=[]
    for m in TOKEN.finditer(src):
        token=m[0]
        if category(token)not in ("name","number","string"):
            continue
        for other in sorted(allowed):
            if other==token or category(other)!=category(token) or len(other)>48:
                continue
            common=iou(fragment(token),fragment(other))
            score=(.3*(other in words)+.14*(token in words)+.16*common+.05*math.log1p(visible[other])
                  +.07*(other in context))
            if score<=.10:
                continue
            possible.append((score,m.start(),m.end(),other))
    for vote,a,b,t in heapq.nlargest(limit,possible):
        changed=src[:a]+t+src[b:]
        yield vote,Edit(src,changed,path,line,"visible token")


def replacements(memory,text,path,line,brief,maximum=48):
    lines=text.splitlines()
    original_line=lines[line-1]
    direct=list(identifier_edits(text,path,line,brief,limit=20))
    borrowed=memory.propose(original_line,brief,path,line,64)[:maximum-12]
    summary=Counter(split(text[:130000]))
    local=Counter(split("\n".join(lines[max(0,line-8):line+7])))
    words=set(split(brief))
    location=fragment(brief)
    seen=set()
    candidates=[]
    inputs=[]
    for rank,p,measures,count,seed in [*borrowed,*[(s*2,e,[0.]*7,1,None)for s,e in direct]]:
        edit=p.edit if seed else p
        a,b=edit.removed,edit.added
        tag=edit.after
        if tag in seen or len(candidates)>=maximum:
            continue
        seen.add(tag)
        indicators=[int(bool(seed)),rank,count,*measures[:6],len(a),len(b),len(set(a)),len(set(b)),
          len(edit.before),len(edit.after),shape(a)==shape(b),len(a)==len(b),
          len(set(a)&set(b)),len(set(edit.before)&set(b)),len(set(edit.after)&set(a)),
          overlap(a,words),overlap(b,words),overlap(a,summary),overlap(b,summary),
          overlap(a,local),overlap(b,local),iou(fragment(" ".join(b)),location),
          iou(fragment(" ".join(a)),location),len(edit.new),len(edit.old),
          abs(len(edit.new)-len(edit.old)),len(b)==0,len(a)==0,len(local),len(lines)]
        for slot in (a,b):
            indicators+=[sum(category(w)==sym for w in slot)for sym in ("name","number","string",".","(",",","=")]
            indicators.extend([sum(1 for w in slot if w in summary),sum(1 for w in slot if w in local),
                    sum(1 for w in slot if w in words),sum(summary[w]for w in slot),
                    sum(local[w]for w in slot),max((len(w)for w in slot),default=0)])
        if seed:
            indicators.extend(list(p.descriptor[:24]))
        else:
            indicators.extend([0.]*24)
        candidates.append(edit)
        inputs.append(indicators)
    if not candidates:
        return [],np.empty((0,176),dtype="f")
    x=np.asarray(inputs,dtype="f")
    z=np.sign(x)*np.log1p(abs(x))
    return candidates,features(np.hstack([z,(z-z.mean(0))/np.maximum(.3,z.std(0))]))


@lru_cache(maxsize=1)
def familiar():
    return Examples.load()


def unverified(reader,project,brief,focus,protected=(),count=3):
    """Source-only alternatives. No history or verification evidence can be fabricated by this path."""
    from .analogy import overlay
    names=set(re.findall(r"\b[a-zA-Z_]\w*\b",brief))
    proposals=[]
    taken=set()
    localize=reader.branch("site") if hasattr(reader,"branch")else Mind(MODELS/"propose.npz")
    ranker=reader.branch("amend") if hasattr(reader,"branch")else localize
    for location in focus[:2]:
        path=location["path"]
        if path in protected or not path.endswith(".py") or project.files[path].status!="parsed":
            continue
        text=project.source(path)
        sizes=[(i,j)for n,i,j in project.files[path].symbols if n in names]
        bounds=min(sizes,key=lambda x:x[1]-x[0])if sizes else (1,None)
        ids,x=broad(brief,text,*bounds)
        if not ids:continue
        if len(x)>196:
            order=np.argsort(-x[:,0],kind="stable")[:196]
            ids=[ids[i]for i in order]
            x=x[order]
        importance=localize.read("locate",x)
        for i in importance.order()[:2]:
            candidates,inputs=replacements(familiar(),text,path,ids[i],brief)
            if not candidates:
                continue
            scores=ranker.read("repair",inputs)
            for j in scores.order()[:8]:
                edit=candidates[j]
                if edit.identity in taken:continue
                try:
                    overlay(project,[edit])
                except (ValueError,SyntaxError,TypeError,OverflowError,RecursionError):
                    continue
                proposals.append(dict(source=project.revision,file=path,site=ids[i],
                          old=edit.old,new=edit.new,provenance=edit.reason,observed_effect=None,
                          location=float(importance.p[i]),estimate=float(scores.p[j]),model=ranker.identity,
                          claim="syntactically plausible, behavior unknown",permission=None))
                taken.add(edit.identity)
                break
            if len(proposals)>=count:
                return proposals
    return proposals
